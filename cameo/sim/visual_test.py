#!/usr/bin/env python3
"""Visual test of the chicken cannon in Cameo: a real window (Xvfb + software OpenGL),
the cannon is ordered (Lua) to fire at an enemy building, screenshots are taken.

Usage: visual_test.py CAMEO_SRC OUT_DIR
"""
import os, pathlib, re, shutil, subprocess, sys, time

src = pathlib.Path(sys.argv[1]).resolve()
out = pathlib.Path(sys.argv[2]).resolve()
sys.path.insert(0, str(src / 'tools' / 'ai'))
import run_ai_match_batch as H  # noqa: E402

variant = 'visual_chickcannon'
matchup = {'side_a': {'faction': 'dongtao', 'bot': 'medium'}, 'side_b': {'faction': 'ra1_soviets', 'bot': 'medium'}, 'variant': variant}
support = out / 'support'
shutil.rmtree(support, ignore_errors=True)
mdir = support / H.USER_MAP_DIR / variant
mdir.parent.mkdir(parents=True)
H.write_variant_from_oramap(H.DEFAULT_MAP, mdir, matchup, 2)
(support / 'Logs').mkdir()

my = (mdir / 'map.yaml').read_text(encoding='utf-8')
spawns = H.mp_spawn_cells(my)
sx, sy = spawns[0]
bounds = re.search(r'Bounds: (\d+),(\d+),(\d+),(\d+)', my).groups()
cx = int(bounds[0]) + int(bounds[2]) // 2; cy = int(bounds[1]) + int(bounds[3]) // 2
dx, dy = cx - sx, cy - sy; n = max(1, (dx * dx + dy * dy) ** 0.5)
def at(d):
    return int(sx + dx / n * d), int(sy + dy / n * d)
c = at(4); t1 = at(16); t2 = at(26); t3 = at(min(70, int(n) * 2 - 6))
my = my.rstrip('\n') + f"""
	cannon: dt_chickcannon
		Owner: Multi0
		Location: {c[0]},{c[1]}
		Facing: 384
	target: ra1_powerplant
		Owner: Multi1
		Location: {t1[0]},{t1[1]}
	target2: ra1_soviets_heavytank
		Owner: Multi1
		Location: {t2[0]},{t2[1]}
	target3: ra1_powerplant
		Owner: Multi1
		Location: {t3[0]},{t3[1]}
"""
(mdir / 'map.yaml').write_text(my, encoding='utf-8')
rules = (mdir / H.HARNESS_RULES_NAME).read_text(encoding='utf-8')
rules = rules.replace('GameSpeed: maximum', 'GameSpeed: default')
rules = rules.replace('\t-AdaptiveGameSpeed:\n', '')
rules = rules.replace('World:\n', 'World:\n\tLuaScript:\n\t\tScripts: chick.lua\n', 1)
rules += """
Player:
	Shroud:
		FogCheckboxEnabled: False
		FogCheckboxLocked: True
		ExploredMapCheckboxEnabled: True
		ExploredMapCheckboxLocked: True
"""
(mdir / H.HARNESS_RULES_NAME).write_text(rules, encoding='utf-8')
(mdir / 'chick.lua').write_text("""
WorldLoaded = function()
	local c = Map.NamedActor("cannon")
	local t = Map.NamedActor("target")
	local t2 = Map.NamedActor("target2")
	print("cannon " .. tostring(c) .. " target " .. tostring(t))
	t2.Stance = "HoldFire"
	Camera.Position = WPos.New((c.CenterPosition.X + t.CenterPosition.X) / 2, (c.CenterPosition.Y + t.CenterPosition.Y) / 2, 0)
	Trigger.AfterDelay(50, function()
		print("tick " .. DateTime.GameTime .. " attack ordered, can attack: " .. tostring(c.CanTarget(t)))
		c.Stop()
		c.Attack(t, true, true)
	end)
	Trigger.OnDamaged(t, function(self, attacker, dmg) print("tick " .. DateTime.GameTime .. " target damaged by " .. attacker.Type .. " (" .. dmg .. ")") end)
	Trigger.OnKilled(t, function()
		print("tick " .. DateTime.GameTime .. " target destroyed, now the moving tank")
		t2.Move(CPos.New(t2.Location.X + 8, t2.Location.Y), 0)
		c.Attack(t2, true, true)
	end)
	Trigger.OnDamaged(t2, function(self, attacker, dmg) print("tick " .. DateTime.GameTime .. " tank damaged by " .. attacker.Type .. " (" .. dmg .. ")") end)
	local t3 = Map.NamedActor("target3")
	print("far target at " .. tostring(t3.Location) .. ", cannon at " .. tostring(c.Location))
	Trigger.OnDamaged(t3, function(self, attacker, dmg) print("tick " .. DateTime.GameTime .. " FAR target damaged by " .. attacker.Type .. " (" .. dmg .. ")") end)
	local loc3 = t3.Location
	local g1 = nil
	local function glider()
		local gs = Utils.Where(Map.ActorsInWorld, function(a) return a.Type == "dt_glidechicken" and not a.IsDead and a ~= g1 end)
		return gs[1]
	end
	Trigger.OnDamaged(c, function(self, attacker, dmg) print("tick " .. DateTime.GameTime .. " CANNON damaged by " .. attacker.Type .. " (" .. dmg .. "), hp " .. c.Health) end)
	Trigger.AfterDelay(600, function()
		print("tick " .. DateTime.GameTime .. " far catapult ordered, hp " .. c.Health)
		c.Stop()
		c.Attack(t3, true, true)
	end)
	Trigger.AfterDelay(900, function()
		c.Stop()
		print("tick " .. DateTime.GameTime .. " deploy 1 (glide)")
		Camera.Position = c.CenterPosition
		local t4 = Actor.Create("ra1_powerplant", true, { Owner = t2.Owner, Location = loc3 })
		Trigger.OnDamaged(t4, function(self, attacker, dmg) print("tick " .. DateTime.GameTime .. " NEW target damaged by " .. attacker.Type .. " (" .. dmg .. ")") end)
		c.LaunchGlideChicken()
		Trigger.AfterDelay(40, function()
			local g = glider()
			g1 = g
			if g then
				local function follow()
					if not g.IsDead and g.IsInWorld then
						Camera.Position = g.CenterPosition
						print("tick " .. DateTime.GameTime .. " glider alt " .. g.CenterPosition.Z .. " facing " .. tostring(g.Facing))
						Trigger.AfterDelay(50, follow)
					end
				end
				follow()
			end
			print("tick " .. DateTime.GameTime .. " glider 1: " .. tostring(g) .. (g and (" alt " .. g.CenterPosition.Z) or ""))
			if g then
				g.GlideTo(loc3)
				Trigger.OnRemovedFromWorld(g, function() print("tick " .. DateTime.GameTime .. " glider 1 gone") end)
			end
		end)
	end)
	Trigger.AfterDelay(1300, function()
		c.Stop()
		print("tick " .. DateTime.GameTime .. " deploy 2 (no order), hp " .. c.Health)
		c.LaunchGlideChicken()
		Trigger.AfterDelay(40, function()
			local g = glider()
			print("tick " .. DateTime.GameTime .. " glider 2: " .. tostring(g))
			if g then Trigger.OnRemovedFromWorld(g, function() print("tick " .. DateTime.GameTime .. " glider 2 gone, cannon hp " .. (c.IsDead and 0 or c.Health)) end) end
		end)
	end)
	-- 1.7.1: Criminal Dong Tao shoots a helicopter by itself; egg rain falls on a building
	Trigger.AfterDelay(1400, function()
		local cr = Actor.Create("dt_criminal", true, { Owner = c.Owner, Location = CPos.New(c.Location.X + 2, c.Location.Y + 3) })
		local h = Actor.Create("ra1_soviets_hindattackhelicopter", true, { Owner = t2.Owner, Location = CPos.New(c.Location.X + 9, c.Location.Y + 3) })
		h.Stop()
		Trigger.OnDamaged(h, function(self, attacker, dmg) print("tick " .. DateTime.GameTime .. " HELI damaged by " .. attacker.Type .. " (" .. dmg .. ")") end)
		Trigger.OnKilled(h, function() print("tick " .. DateTime.GameTime .. " HELI destroyed") end)
		print("tick " .. DateTime.GameTime .. " criminal hp " .. cr.Health .. " / heli spawned")
		local al = Actor.Create("dt_altar", true, { Owner = c.Owner, Location = CPos.New(c.Location.X - 6, c.Location.Y - 4) })
		local t5 = Actor.Create("ra1_powerplant", true, { Owner = t2.Owner, Location = CPos.New(c.Location.X + 12, c.Location.Y - 6) })
		Trigger.OnDamaged(t5, function(self, attacker, dmg) print("tick " .. DateTime.GameTime .. " EGGRAIN target damaged by " .. attacker.Type .. " (" .. dmg .. ")") end)
		Trigger.AfterDelay(60, function()
			Camera.Position = t5.CenterPosition
			al.ActivateNukePower(t5.Location)
			print("tick " .. DateTime.GameTime .. " egg rain launched")
		end)
	end)
	Trigger.AfterDelay(2900, function() print("tick " .. DateTime.GameTime .. " tank " .. (t2.IsDead and "dead" or tostring(t2.Location)) .. ", cannon hp " .. c.Health) end)
	Trigger.AfterDelay(2400, function() print("tick " .. DateTime.GameTime .. " END cannon at " .. tostring(c.Location) .. " hp " .. c.Health) end)
end
""", encoding='utf-8')

engine = src / 'engine'
args = ['dotnet', 'bin/OpenRA.dll', 'Game.Mod=cameo', 'Sound.Device=none', 'Engine.EngineDir=..',
        f'Engine.ModSearchPaths={src / "mods"},{engine / "mods"}', f'Engine.SupportDir={support}',
        f'Launch.Map={variant}', 'Launch.Benchmark=vis-', 'Graphics.VSync=False', 'Graphics.Mode=Windowed',
        'Graphics.WindowedSize=1280,720', 'Graphics.UIScale=1']
p = subprocess.Popen(args, cwd=engine, stdout=open(out / 'game.log', 'w'), stderr=subprocess.STDOUT)
shots = out / 'shots'; shots.mkdir(exist_ok=True)
t0 = time.time(); k = 0
while p.poll() is None and time.time() - t0 < 560:
    time.sleep(1.5)
    if time.time() - t0 > 25:
        subprocess.run(['import', '-window', 'root', '-resize', '960x540', '-quality', '80', str(shots / f'{k:03d}.jpg')], timeout=20)
        k += 1
p.kill()
for f in sorted((support / 'Logs').glob('*.log')):
    print('=====', f.name); print(f.read_text(errors='replace')[-6000:])
print('===== game.log'); print((out / 'game.log').read_text(errors='replace')[-3000:])
print('shots', k)
