#region Copyright & License Information
/*
 * Coq & Conquer - a Bullet that lets its owner see where it flies.
 * Used by the chicken cannon: the plucked Dong Tao reveals the map
 * around itself while gliding, and around the crash site for a while.
 * Licensed under the GNU General Public License v3, like OpenRA.
 */
#endregion

using OpenRA.GameRules;
using OpenRA.Mods.Common.Effects;
using OpenRA.Mods.Common.Projectiles;
using OpenRA.Traits;

namespace OpenRA.Mods.Example.Projectiles
{
	[Desc("Bullet that reveals the map to its owner (and allies) around itself while flying, and around the impact point.")]
	public class RevealingBulletInfo : BulletInfo
	{
		[Desc("Radius revealed around the projectile while it flies.")]
		public readonly WDist RevealRadius = new(3072);

		[Desc("Ticks between two reveal updates while flying.")]
		public readonly int RevealInterval = 3;

		[Desc("How long (in ticks) each in-flight reveal stays.")]
		public readonly int RevealDuration = 10;

		[Desc("Radius revealed around the impact point.")]
		public readonly WDist ImpactRevealRadius = new(4096);

		[Desc("How long (in ticks) the impact point stays revealed.")]
		public readonly int ImpactRevealDuration = 100;

		public override IProjectile Create(ProjectileArgs args) { return new RevealingBullet(this, args); }
	}

	public class RevealingBullet : Bullet
	{
		readonly RevealingBulletInfo info;
		readonly Player owner;
		int revealTicks;

		public RevealingBullet(RevealingBulletInfo info, ProjectileArgs args)
			: base(info, args)
		{
			this.info = info;
			owner = args.SourceActor.Owner;
		}

		void Reveal(World world, WDist radius, int duration)
		{
			var ground = new WPos(pos.X, pos.Y, 0);
			world.AddFrameEndTask(w => w.Add(new RevealShroudEffect(ground, radius,
				Shroud.SourceType.Visibility, owner, PlayerRelationship.Ally, 0, duration)));
		}

		public override void Tick(World world)
		{
			base.Tick(world);

			if (--revealTicks <= 0)
			{
				revealTicks = info.RevealInterval;
				Reveal(world, info.RevealRadius, info.RevealDuration);
			}
		}

		protected override void Explode(World world)
		{
			Reveal(world, info.ImpactRevealRadius, info.ImpactRevealDuration);
			base.Explode(world);
		}
	}
}
