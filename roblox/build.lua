-- Runs once from the command bar in Edit mode: builds sets, props and characters, then installs the player script.
local Lighting, RS, Players = game:GetService("Lighting"), game:GetService("ReplicatedStorage"), game:GetService("Players")
local DATA, PLAYER = [==[@DATA@]==], [==[@PLAYER@]==]
local data = game:GetService("HttpService"):JSONDecode(DATA)
for _, n in {"Sets", "Props"} do local o = workspace:FindFirstChild(n); if o then o:Destroy() end end
local old = RS:FindFirstChild("SBT"); if old then old:Destroy() end
for _, n in {"Baseplate", "SpawnLocation"} do local o = workspace:FindFirstChild(n); if o then o:Destroy() end end
local store = Instance.new("Folder"); store.Name = "SBT"; store.Parent = RS
local rigs = Instance.new("Folder"); rigs.Name = "Rigs"; rigs.Parent = store
local sv = Instance.new("StringValue"); sv.Name = "Data"; sv.Value = DATA; sv.Parent = store
Players.CharacterAutoLoads = false

local C, M = Color3.fromHex, Enum.Material
local setsF = Instance.new("Folder"); setsF.Name = "Sets"; setsF.Parent = store
local propsF = Instance.new("Folder"); propsF.Name = "Props"; propsF.Parent = store
local model, base
local function start(name, parent, at)
	model = Instance.new("Model"); model.Name = name; base = at
	local o = Instance.new("Part"); o.Name = "Origin"; o.Size = Vector3.one * .2; o.Transparency = 1; o.Anchored = true; o.CanCollide = false; o.CFrame = CFrame.new(at); o.Parent = model
	model.PrimaryPart = o; model.Parent = parent
end
local function P(x, y, z, w, h, d, color, mat, shape, rot)
	local p = Instance.new("Part"); p.Anchored = true; p.Size = Vector3.new(w, h, d); p.Color = C(color); p.Material = mat or M.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
	if shape then p.Shape = Enum.PartType[shape] end
	p.CFrame = CFrame.new(base + Vector3.new(x, y, z)) * (rot or CFrame.new()); p.Parent = model
	return p
end
local UP = CFrame.Angles(0, 0, math.rad(90))
local function lamp(x, y, z, color, range, b)
	local p = P(x, y, z, 1, 1, 1, color, M.Neon, "Ball"); p.CastShadow = false
	local l = Instance.new("PointLight"); l.Color = C(color); l.Range = range; l.Brightness = b or 1.2; l.Parent = p
end
local function room(wall, floor, floorMat, trim)
	P(0, -.5, 4, 44, 1, 40, floor, floorMat)
	P(0, 9, -9, 44, 18, 1, wall); P(0, .8, -8.4, 44, 1.6, .3, trim); P(0, 17.5, -8.3, 44, 1, .4, trim)
	P(-16, 9, 4, 1, 18, 30, wall); P(16, 9, 4, 1, 18, 30, wall)
end
local function window(x, y, glass)
	P(x, y, -8.4, 5, 5.6, .3, "f5f0e6"); P(x, y, -8.25, 4.3, 4.9, .2, glass, M.Glass); P(x, y, -8.1, .25, 5, .2, "f5f0e6"); P(x, y, -8.1, 4.4, .25, .2, "f5f0e6")
end
local function books(x, y, z, n)
	local cols = {"d64545", "3f7fd1", "e8b13a", "4aa564", "8e55c7"}
	for i = 1, n do P(x + i * .42, y + .6, z, .36, 1.1 + (i % 3) * .18, .8, cols[i % 5 + 1]) end
end
local function tree(x, z, s, leaf)
	P(x, 2 * s, z, 1.1 * s, 4 * s, 1.1 * s, "6b4a2f", M.Wood)
	for k = 0, 2 do P(x, (4.4 + k * 1.9) * s, z, (5.4 - k * 1.4) * s, 1.9 * s, (5.4 - k * 1.4) * s, leaf, M.Grass) end
end
local function table_(x, z, w, color)
	P(x, 2.5, z, w, .35, 2.4, color, M.Wood)
	for _, a in {-1, 1} do for _, b in {-1, 1} do P(x + a * (w / 2 - .3), 1.2, z + b * .9, .35, 2.4, .35, color, M.Wood) end end
end

local function at(i) return Vector3.new(i * 400, 0, 0) end
start("bedroom", setsF, at(1)); room("8f86c9", "a8744a", M.WoodPlanks, "e9e4f5"); window(0, 9.5, "27356b")
P(0, .06, 1, 11, .12, 9, "6a3fb0", M.Fabric); P(8, 1.4, -4, 7, 2, 9, "7a4b2a", M.Wood); P(8, 2.7, -3.4, 6.6, .8, 7.6, "3b7dd8", M.Fabric); P(8, 3.3, -7, 5, .9, 1.8, "ffffff", M.Fabric)
P(-7, 6.8, -8, 6, .3, 1.6, "7a4b2a", M.Wood); books(-9.6, 6.8, -8, 10); P(-6.5, 1.8, -7, 4, 3.6, 2.4, "c98a55", M.Wood); lamp(-6.5, 4.4, -7, "ffd9a0", 26, .8)
P(5, 12, -8.4, 2.6, 2.6, .2, "ffd24a"); P(5, 12, -8.3, 2, 2, .2, "e0557a")
start("kitchen", setsF, at(2)); room("f0cf8a", "e9e4da", M.Marble, "fff6e0"); window(0, 9.2, "9fd6ff")
for i = -4, 4 do for k = -1, 2 do if (i + k) % 2 == 0 then P(i * 3, .03, k * 3, 3, .06, 3, "63b3a6", M.Marble) end end end
P(0, 1.9, -7, 26, 3.8, 3, "3f9c8c"); P(0, 4, -7, 26, .35, 3.4, "f3efe6", M.Marble)
for i = -4, 4 do P(i * 2.9, 1.9, -5.45, 2.4, 3, .15, "57b5a4"); P(i * 2.9 + .8, 2.6, -5.3, .2, .6, .2, "f0e0b0", M.Metal) end
for _, x in {-8, 8} do P(x, 12, -7.6, 8, 4, 2.2, "3f9c8c"); P(x, 12, -6.4, 7.4, 3.4, .15, "57b5a4") end
P(-13, 5.2, -6.4, 4, 10.4, 4, "f2f2f2"); P(5, 4.8, -6.8, 1.6, 1.3, 1.6, "d64545", M.Metal); lamp(0, 15, 1, "fff0cf", 34, 1)
start("classroom", setsF, at(3)); room("dfe7c8", "c2935f", M.WoodPlanks, "f7f3e6")
P(0, 8.6, -8.3, 17, 7, .3, "8a5a30", M.Wood); P(0, 8.6, -8.1, 16, 6.2, .2, "2f6b4f", M.Slate)
P(-3, 9.6, -7.95, 5, .2, .1, "ffffff"); P(-2, 8.6, -7.95, 7, .2, .1, "ffffff"); P(-3.5, 7.6, -7.95, 4, .2, .1, "ffffff"); P(4, 9, -7.95, 1.4, 1.4, .1, "ffe27a")
table_(8, -5, 5, "8a5a30"); for _, x in {-5.6, 5.6} do table_(x, 3.4, 4, "c98a55"); P(x, 1.4, 5.8, 2.2, .3, 2, "3f7fd1"); P(x, 2.8, 6.8, 2.2, 2.4, .3, "3f7fd1") end
P(-2.6, 1.05, 1.8, 2.2, .3, 2, "3f7fd1")
for i = -5, 5 do P(i * 2.4, 15.4, -8, 1.3, 1.3, .1, ({"e0557a", "ffd24a", "4aa564", "3f7fd1"})[i % 4 + 1], nil, nil, CFrame.Angles(0, 0, math.rad(45))) end
start("shop", setsF, at(4)); room("bfe0d0", "e8c79a", M.Marble, "ffffff")
for i = -7, 7 do P(i * 2, 13.6, -6.4, 2, .4, 4, i % 2 == 0 and "e0554f" or "ffffff", M.Fabric, nil, CFrame.Angles(math.rad(22), 0, 0)) end
for k = 0, 2 do P(0, 5 + k * 2.6, -8, 22, .3, 1.8, "8a5a30", M.Wood); for i = -9, 9 do if (i + k) % 2 == 0 then P(i * 1.1, 5.7 + k * 2.6, -8, .9, .9 + (i % 3) * .2, 1, ({"d99a4e", "f4a6c0", "c97b3d", "ffe0a8"})[(i + k) % 4 + 1], nil, "Ball") end end end
P(0, 1.8, -5.6, 20, 3.6, 2, "a8683a", M.Wood); P(0, 3.7, -5.6, 20.6, .3, 2.6, "f3efe6", M.Marble); lamp(-5, 14, 0, "ffe6b8", 30, 1); lamp(5, 14, 0, "ffe6b8", 30, 1)
local function outside(ground, mat) P(0, -.5, -10, 160, 1, 120, ground, mat) end
start("street", setsF, at(5)); outside("5f9e4a", M.Grass); P(0, .05, 2, 160, .1, 12, "54565e", M.Asphalt); P(0, .15, -6, 160, .3, 4, "b9b9bd", M.Concrete)
for i = -10, 10 do P(i * 5, .12, 4.5, 2.4, .05, .4, "f3e8b0") end
for n, h in {{-15, "d98a4e", 11}, {0, "5fa8b0", 14}, {15, "c96a78", 12}} do
	local x, c, t = h[1], h[2], h[3]
	P(x, t / 2, -16, 12, t, 10, c, M.Brick)
	for k = 0, 3 do P(x, t + .5 + k, -16, 13.4 - k * 3.2, 1, 11, "4a3f66", M.Slate) end
	P(x, 2.4, -10.9, 2.6, 4.8, .3, "6b3f28", M.Wood)
	for _, dx in {-3.8, 3.8} do P(x + dx, 8, -10.9, 2.6, 2.8, .3, "ffffff"); P(x + dx, 8, -10.75, 2.1, 2.3, .2, "ffe9a0", M.Neon) end
end
for _, x in {-7.5, 7.5} do P(x, 4.5, -5.6, .4, 9, .4, "2e2f36", M.Metal); lamp(x, 9.4, -5.6, "ffd98a", 30, .5); tree(x * 2.6, -7, .9, "4f9a4a") end
start("forest", setsF, at(6)); outside("4a7d3f", M.Grass); P(0, .05, 0, 9, .1, 90, "8a6a48", M.Ground)
math.randomseed(7)
for i = 1, 46 do
	local side = i % 2 == 0 and 1 or -1
	tree(side * math.random(8, 34), math.random(-40, 0), .9 + math.random() * .8, ({"2f6b45", "3a7d4d", "285c40"})[i % 3 + 1])
end
for i = 1, 26 do local x = math.random(5, 9) * (i % 2 == 0 and 1 or -1); P(x, .5, math.random(-12, 6), .5, .5, .5, ({"ff9ac0", "ffe27a", "c9a6ff"})[i % 3 + 1], nil, "Ball") end
for _, x in {-5.5, 5.5} do lamp(x, 3.4, -5, "ffe3a0", 18, .3); P(x, 1.5, -5, .35, 3, .35, "3a3a44", M.Metal) end

local far = Vector3.new(0, -500, 0)
start("suitcase", propsF, far); P(0, 1.3, 0, 3, 2.3, 1, "a8323a", M.Leather); P(0, 2.65, 0, 1.1, .4, .3, "3a2020"); for _, x in {-.9, .9} do P(x, 1.3, .03, .3, 2.36, 1.02, "e0b060") end
start("table", propsF, far); table_(0, 0, 3, "8b5a2b")
start("cake", propsF, far); table_(0, 0, 2.2, "a8683a"); P(0, 3.1, 0, 1, 1.5, 1.5, "f7b6cc", nil, "Cylinder", UP); P(0, 3.75, 0, .3, 1.55, 1.55, "ffffff", nil, "Cylinder", UP); P(0, 4.2, 0, .14, .7, .14, "7fc8ff"); P(0, 4.65, 0, .25, .25, .25, "ffd24a", M.Neon, "Ball")
start("gate", propsF, far)
for _, x in {-4.6, 4.6} do P(x, 4, 0, 1.6, 8, 1.6, "77727f", M.Cobblestone); P(x, 8.3, 0, 2, .6, 2, "5e5a66", M.Slate); lamp(x, 9.3, 0, "ffe9a8", 20, .3) end
for i = -7, 7 do P(i * .54, 3.4, 0, .2, 6.6, .2, "2b2d35", M.Metal); P(i * .54, 6.9, 0, .35, .5, .35, "d9b04a", M.Metal) end
for _, y in {1.2, 5.6} do P(0, y, 0, 8, .3, .3, "2b2d35", M.Metal) end

-- characters: Roblox's own R6 body, hair from the catalogue
local function rig(id, c)
	local r
	for _, hair in {c.hair, 0} do
		local d = Instance.new("HumanoidDescription")
		d.HeadColor = C(c.skin); d.TorsoColor = C(c.top); d.LeftArmColor = C(c.top); d.RightArmColor = C(c.top); d.LeftLegColor = C(c.bottom); d.RightLegColor = C(c.bottom)
		if hair ~= 0 then d.HairAccessory = tostring(hair) end
		local ok, res = pcall(function() return Players:CreateHumanoidModelFromDescription(d, Enum.HumanoidRigType.R6) end)
		if ok then r = res; break end
		warn("SBT: " .. id .. " with hair " .. hair .. ": " .. tostring(res))
	end
	assert(r, "could not create " .. id)
	r.Name = id
	local hum = r:FindFirstChildOfClass("Humanoid"); hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None; hum.EvaluateStateMachine = false
	for _, n in {"Animate"} do local s = r:FindFirstChild(n); if s then s:Destroy() end end
	local root, head, torso = r.HumanoidRootPart, r.Head, r.Torso
	root.Anchored = true; r.PrimaryPart = root
	for _, p in r:GetDescendants() do if p:IsA("BasePart") then p.CanCollide = false end end
	local face = head:FindFirstChild("face"); if face then face:Destroy() end
	local function stick(to, cf, size, color, name)
		local p = Instance.new("Part"); p.Name = name or "Extra"; p.Size = size; p.Color = C(color); p.Material = M.SmoothPlastic; p.CanCollide = false; p.Massless = true
		p.CFrame = to.CFrame * cf; p.Parent = r
		local w = Instance.new("WeldConstraint"); w.Part0 = to; w.Part1 = p; w.Parent = p
		return p
	end
	local plate = stick(head, CFrame.new(0, 0, -.63), Vector3.new(1.1, 1.05, .02), "ffffff", "FacePlate"); plate.Transparency = 1; plate.CastShadow = false
	local g = Instance.new("SurfaceGui"); g.Name = "Gui"; g.Face = Enum.NormalId.Front; g.CanvasSize = Vector2.new(400, 400); g.LightInfluence = 1; g.Parent = plate
	for _, a in {{"Left Arm"}, {"Right Arm"}} do stick(r[a[1]], CFrame.new(0, -.88, 0), Vector3.new(1.02, .28, 1.02), c.skin) end   -- hands
	if c.skirt then stick(torso, CFrame.new(0, -1.35, 0), Vector3.new(2.5, 1.1, 1.6), c.top) end
	if c.apron then stick(torso, CFrame.new(0, -.2, -.53), Vector3.new(1.5, 1.7, .08), c.apron) end
	if c.scarf then stick(torso, CFrame.new(0, .95, 0), Vector3.new(1.7, .4, 1.3), c.scarf); stick(torso, CFrame.new(.4, .2, -.56), Vector3.new(.45, 1.3, .12), c.scarf) end
	if c.hat then stick(head, CFrame.new(0, .62, 0), Vector3.new(2, .15, 2), c.hat); stick(head, CFrame.new(0, 1.15, 0), Vector3.new(1.35, 1, 1.35), c.hat) end
	r.Parent = rigs
end
for id, c in data.cast do rig(id, c) end

local sky = Lighting:FindFirstChildOfClass("Atmosphere") or Instance.new("Atmosphere"); sky.Density = .25; sky.Parent = Lighting
local bloom = Lighting:FindFirstChildOfClass("BloomEffect") or Instance.new("BloomEffect"); bloom.Intensity = .35; bloom.Threshold = 2; bloom.Size = 16; bloom.Parent = Lighting
Lighting.GlobalShadows = true; Lighting.ExposureCompensation = -.15; Lighting.EnvironmentDiffuseScale = .6; Lighting.EnvironmentSpecularScale = .3
local sps = game:GetService("StarterPlayer").StarterPlayerScripts
local prev = sps:FindFirstChild("SBTPlayer"); if prev then prev:Destroy() end
local ls = Instance.new("LocalScript"); ls.Name = "SBTPlayer"; ls.Source = PLAYER; ls.Parent = sps
print("SBT ready: " .. #rigs:GetChildren() .. " characters, " .. #setsF:GetChildren() .. " sets")
return true
