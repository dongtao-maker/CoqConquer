#region Copyright & License Information
/*
 * Coq et Conquer (Dong Tao / Rodents content pack) - the chicken cannon's glide launch.
 * This file is part of OpenRA, which is free software. It is made
 * available to you under the terms of the GNU General Public License
 * as published by the Free Software Foundation, either version 3 of
 * the License, or (at your option) any later version. For more
 * information, see COPYING.
 */
#endregion

using System.Collections.Generic;
using OpenRA.Activities;
using OpenRA.Mods.Common;
using OpenRA.Mods.Common.Activities;
using OpenRA.Mods.Common.Orders;
using OpenRA.Mods.Common.Traits;
using OpenRA.Primitives;
using OpenRA.Scripting;
using OpenRA.Traits;

namespace OpenRA.Mods.Cameo.Traits
{
	[Desc("Deploying launches a slow gliding actor (see GlideChicken) that the player steers by giving it a move order.")]
	public class ChickenGlideLauncherInfo : TraitInfo
	{
		[ActorReference]
		[FieldLoader.Require]
		[Desc("Actor launched on deploy.")]
		public readonly string Actor = null;

		[Desc("Ticks before the next launch.")]
		public readonly int Cooldown = 375;

		[Desc("Height above the launcher where the glider appears.")]
		public readonly WDist LaunchHeight = new(256);

		[Desc("Select the glider right after launch, so the next click steers it.")]
		public readonly bool SelectGlider = true;

		public readonly string LaunchSound = null;

		[CursorReference]
		public readonly string DeployCursor = "deploy";

		[CursorReference]
		public readonly string DeployBlockedCursor = "deploy-blocked";

		[VoiceReference]
		public readonly string Voice = "Action";

		[Desc("Never drive to get a target in range: with a map-wide weapon range, the engine's path search " +
			"(limited to 50 cells) would crash. The cannon only fires from where it stands.")]
		public readonly bool BlockChaseMoves = true;

		public override object Create(ActorInitializer init) { return new ChickenGlideLauncher(this); }
	}

	public class ChickenGlideLauncher : IIssueOrder, IResolveOrder, IIssueDeployOrder, IOrderVoice, ITick, ISelectionBar, IWrapMove
	{
		const string OrderID = "LaunchGlideChicken";
		readonly ChickenGlideLauncherInfo info;
		int cooldown;

		public ChickenGlideLauncher(ChickenGlideLauncherInfo info)
		{
			this.info = info;
		}

		bool Ready => cooldown <= 0;

		IEnumerable<IOrderTargeter> IIssueOrder.Orders
		{
			get { yield return new DeployOrderTargeter(OrderID, 5, () => Ready ? info.DeployCursor : info.DeployBlockedCursor); }
		}

		Order IIssueOrder.IssueOrder(Actor self, IOrderTargeter order, in Target target, bool queued)
		{
			return order.OrderID == OrderID ? new Order(order.OrderID, self, target, queued) : null;
		}

		Order IIssueDeployOrder.IssueDeployOrder(Actor self, bool queued) { return new Order(OrderID, self, queued); }

		bool IIssueDeployOrder.CanIssueDeployOrder(Actor self, bool queued) { return Ready && !self.IsDead; }

		string IOrderVoice.VoicePhraseForOrder(Actor self, Order order) { return order.OrderString == OrderID ? info.Voice : null; }

		void IResolveOrder.ResolveOrder(Actor self, Order order)
		{
			if (order.OrderString != OrderID || !Ready || self.IsDead || !self.IsInWorld)
				return;

			cooldown = info.Cooldown;
			var owner = self.Owner;
			var pos = self.CenterPosition + new WVec(0, 0, info.LaunchHeight.Length);
			var facing = self.TraitOrDefault<IFacing>()?.Facing ?? WAngle.Zero;
			if (info.LaunchSound != null)
				Game.Sound.Play(SoundType.World, info.LaunchSound, self.CenterPosition);

			var wasSelected = self.World.Selection.Contains(self);
			self.World.AddFrameEndTask(w =>
			{
				if (self.IsDead || !self.IsInWorld)
					return;

				var glider = w.CreateActor(info.Actor, new TypeDictionary
				{
					new OwnerInit(owner),
					new CenterPositionInit(pos),
					new FacingInit(facing),
				});

				glider.TraitOrDefault<GlideChicken>()?.SetLauncher(self);

				// A created aircraft stays on the ground: make it rise slowly above the cannon.
				glider.QueueActivity(new TakeOff(glider));

				// Selection is local (not part of the simulation): only the owner's client changes it.
				if (info.SelectGlider && wasSelected && owner == w.LocalPlayer)
					w.Selection.Combine(w, new[] { glider }, false, false);
			});
		}

		void ITick.Tick(Actor self)
		{
			if (cooldown > 0)
				cooldown--;
		}

		Activity IWrapMove.WrapMove(Activity moveInner)
		{
			// MoveWithinRange is only queued by attacks (range chasing); plain moves are left alone.
			if (info.BlockChaseMoves && moveInner is MoveWithinRange)
				return new Wait(25);

			return moveInner;
		}

		float ISelectionBar.GetValue() { return cooldown <= 0 ? 0 : 1f - (float)cooldown / info.Cooldown; }
		Color ISelectionBar.GetColor() { return Color.Gold; }
		bool ISelectionBar.DisplayWhenEmpty => false;
	}

	[Desc("A glider launched by ChickenGlideLauncher. Explodes where the player sends it (move order). " +
		"With no order in time, it falls back on its launcher and damages it.")]
	public class GlideChickenInfo : TraitInfo
	{
		[WeaponReference]
		[FieldLoader.Require]
		[Desc("Weapon detonated where the glider lands.")]
		public readonly string Weapon = null;

		[WeaponReference]
		[Desc("Cosmetic weapon detonated when it falls back on its launcher.")]
		public readonly string BackfireWeapon = null;

		[Desc("Ticks the glider waits for a move order before falling back.")]
		public readonly int WaitTicks = 200;

		[Desc("The glider detonates when it is this close (horizontally) to its destination.")]
		public readonly WDist TriggerRadius = new(768);

		[Desc("Damage to the launcher when the glider falls back, in percent of its current hit points.")]
		public readonly int BackfireDamagePercent = 50;

		public override object Create(ActorInitializer init) { return new GlideChicken(this); }
	}

	public class GlideChicken : IResolveOrder, ITick
	{
		readonly GlideChickenInfo info;
		Actor launcher;
		WPos? destination;
		bool returning;
		bool done;
		int waited;

		public GlideChicken(GlideChickenInfo info)
		{
			this.info = info;
		}

		public void SetLauncher(Actor launcher) { this.launcher = launcher; }

		public void GlideTo(Actor self, WPos target)
		{
			destination = target;
			returning = false;
			self.QueueActivity(false, new Fly(self, Target.FromPos(target)));
		}

		void IResolveOrder.ResolveOrder(Actor self, Order order)
		{
			if (order.OrderString != "Move" || !order.Target.IsValidFor(self))
				return;

			// Aircraft resolves the same order and flies there; we only remember where to explode.
			destination = order.Target.CenterPosition;
			returning = false;
		}

		static int HorizontalDistance(WPos a, WPos b)
		{
			return (new WVec(a.X - b.X, a.Y - b.Y, 0)).Length;
		}

		void ITick.Tick(Actor self)
		{
			if (done || self.IsDead || !self.IsInWorld)
				return;

			if (destination.HasValue)
			{
				if (HorizontalDistance(self.CenterPosition, destination.Value) <= info.TriggerRadius.Length)
					Detonate(self, info.Weapon, null);

				return;
			}

			if (!returning)
			{
				if (++waited < info.WaitTicks)
					return;

				returning = true;
				if (launcher == null || launcher.IsDead || !launcher.IsInWorld)
				{
					Detonate(self, info.Weapon, null);
					return;
				}

				self.QueueActivity(false, new Fly(self, Target.FromActor(launcher)));
				return;
			}

			if (launcher == null || launcher.IsDead || !launcher.IsInWorld)
			{
				Detonate(self, info.Weapon, null);
				return;
			}

			if (HorizontalDistance(self.CenterPosition, launcher.CenterPosition) <= info.TriggerRadius.Length)
				Detonate(self, info.BackfireWeapon, launcher);
		}

		void Detonate(Actor self, string weaponName, Actor backfireOn)
		{
			done = true;
			var map = self.World.Map;
			var ground = map.CenterOfCell(map.CellContaining(self.CenterPosition));
			var pos = new WPos(self.CenterPosition.X, self.CenterPosition.Y, ground.Z);

			if (backfireOn != null)
			{
				var health = backfireOn.TraitOrDefault<IHealth>();
				if (health != null)
					backfireOn.InflictDamage(self, new Damage(System.Math.Max(1, health.HP * info.BackfireDamagePercent / 100)));
			}

			if (weaponName != null && map.Rules.Weapons.TryGetValue(weaponName.ToLowerInvariant(), out var weapon))
				weapon.Impact(Target.FromPos(pos), self);

			self.World.AddFrameEndTask(w => { if (!self.Disposed) self.Dispose(); });
		}
	}

	[ScriptPropertyGroup("Combat")]
	public class ChickenGlideProperties : ScriptActorProperties, Requires<ChickenGlideLauncherInfo>
	{
		public ChickenGlideProperties(ScriptContext context, Actor self)
			: base(context, self) { }

		[Desc("Launch the glide chicken, like the deploy key.")]
		public void LaunchGlideChicken()
		{
			Self.World.IssueOrder(new Order("LaunchGlideChicken", Self, false));
		}
	}

	[ScriptPropertyGroup("Movement")]
	public class GlideChickenProperties : ScriptActorProperties, Requires<GlideChickenInfo>
	{
		readonly GlideChicken glide;

		public GlideChickenProperties(ScriptContext context, Actor self)
			: base(context, self)
		{
			glide = self.Trait<GlideChicken>();
		}

		[Desc("Steer the glider to a cell, where it explodes.")]
		public void GlideTo(CPos cell)
		{
			glide.GlideTo(Self, Self.World.Map.CenterOfCell(cell));
		}
	}
}
