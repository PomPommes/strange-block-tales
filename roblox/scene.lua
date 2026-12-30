-- Runs once from the command bar in Edit mode: builds sets, props and characters, then installs the player script.
local Lighting, RS, Players = game:GetService("Lighting"), game:GetService("ReplicatedStorage"), game:GetService("Players")
local DATA, PLAYER = [==[{"duration": 63.545, "times": [[0.0, 4.0], [4.0, 6.05], [6.05, 11.065], [11.065, 14.33], [14.33, 18.1], [18.1, 21.49], [21.49, 24.555], [24.555, 28.71], [28.71, 32.61], [32.61, 37.18], [37.18, 39.505], [39.505, 44.86], [44.86, 48.195], [48.195, 51.99], [51.99, 56.255], [56.255, 58.285], [58.285, 63.545]], "cast": {"leo": {"scale": 0.85, "skin": "ffd0a0", "top": "9b4ddb", "bottom": "2b3350", "hair": 62234425}, "ivy": {"scale": 0.95, "skin": "ffd0a0", "top": "2fa38a", "bottom": "39405e", "hair": 62724852, "scarf": "d6453d"}, "mom": {"scale": 1.1, "skin": "f5c496", "top": "d8606b", "bottom": "5a3b52", "hair": 376548738, "skirt": true}, "ms_oak": {"scale": 1.1, "skin": "b9794f", "top": "3f6fb5", "bottom": "333333", "hair": 451220849}, "baker": {"scale": 1.1, "skin": "e8b48a", "top": "c8854e", "bottom": "6d4c41", "hair": 0, "apron": "ffffff", "hat": "ffffff"}, "mayor": {"scale": 1.1, "skin": "f1c7a5", "top": "22304f", "bottom": "1a2238", "hair": 0, "hat": "22304f"}}, "shots": [{"set": "street", "time": "sunset", "camera": {"move": "push_in", "framing": "wide", "target": "leo"}, "actors": [{"id": "leo", "spot": "center", "facing": "camera", "emotion": "neutral", "action": "shadow_act", "tint": null}], "props": [], "effect": "none"}, {"set": "bedroom", "time": "night", "camera": {"move": "push_in", "framing": "medium", "target": "case"}, "actors": [{"id": "leo", "spot": "left", "facing": "right", "emotion": "shocked", "action": "cower", "tint": null}], "props": [{"id": "case", "type": "suitcase", "spot": "right", "color": "#b0413e", "scale": 1.0}], "effect": "speed_lines"}, {"set": "classroom", "time": "day", "camera": {"move": "static", "framing": "wide", "target": "set"}, "actors": [{"id": "ms_oak", "spot": "center", "facing": "camera", "emotion": "neutral", "action": "shadow_act", "tint": null}, {"id": "leo", "spot": "front_left", "facing": "away", "emotion": "laughing", "action": "sit", "tint": null}], "props": [], "effect": "none"}, {"set": "shop", "time": "day", "camera": {"move": "pan_right", "framing": "medium", "target": "baker"}, "actors": [{"id": "baker", "spot": "left", "facing": "camera", "emotion": "smug", "action": "shadow_act", "tint": null}, {"id": "mayor", "spot": "right", "facing": "camera", "emotion": "angry", "action": "idle", "tint": null}], "props": [{"id": "cake", "type": "cake", "spot": "center", "color": "#f4a6c0", "scale": 1.0}], "effect": "none"}, {"set": "bedroom", "time": "night", "camera": {"move": "static", "framing": "close", "target": "leo"}, "actors": [{"id": "leo", "spot": "center", "facing": "camera", "emotion": "scared", "action": "idle", "tint": null}], "props": [{"id": "case", "type": "suitcase", "spot": "right", "color": "#b0413e", "scale": 1.0}], "effect": "dark_vignette"}, {"set": "kitchen", "time": "day", "camera": {"move": "static", "framing": "medium", "target": "ivy"}, "actors": [{"id": "leo", "spot": "left", "facing": "ivy", "emotion": "scared", "action": "idle", "tint": null}, {"id": "ivy", "spot": "right", "facing": "leo", "emotion": "suspicious", "action": "idle", "tint": null}], "props": [{"id": "t", "type": "table", "spot": "center", "color": "#8b5a2b", "scale": 1.0}], "effect": "none"}, {"set": "kitchen", "time": "day", "camera": {"move": "push_in", "framing": "close", "target": "ivy"}, "actors": [{"id": "ivy", "spot": "center", "facing": "camera", "emotion": "sad", "action": "shadow_act", "tint": null}], "props": [], "effect": "flash"}, {"set": "street", "time": "night", "camera": {"move": "pan_left", "framing": "wide", "target": "set"}, "actors": [{"id": "leo", "spot": "left", "facing": "right", "emotion": "scared", "action": "walk", "tint": null}, {"id": "ivy", "spot": "right", "facing": "right", "emotion": "scared", "action": "walk", "tint": null}], "props": [], "effect": "fog"}, {"set": "forest", "time": "night", "camera": {"move": "pull_out", "framing": "wide", "target": "g"}, "actors": [{"id": "leo", "spot": "front_left", "facing": "away", "emotion": "sad", "action": "idle", "tint": null}, {"id": "ivy", "spot": "front_right", "facing": "away", "emotion": "sad", "action": "idle", "tint": null}], "props": [{"id": "g", "type": "gate", "spot": "center", "color": "#444a55", "scale": 1.2}], "effect": "fog"}, {"set": "forest", "time": "night", "camera": {"move": "push_in", "framing": "medium", "target": "mom"}, "actors": [{"id": "mom", "spot": "center", "facing": "away", "emotion": "sad", "action": "walk", "tint": null}], "props": [], "effect": "dark_vignette"}, {"set": "forest", "time": "night", "camera": {"move": "static", "framing": "close", "target": "leo"}, "actors": [{"id": "leo", "spot": "center", "facing": "camera", "emotion": "crying", "action": "idle", "tint": null}], "props": [], "effect": "none"}, {"set": "forest", "time": "night", "camera": {"move": "pan_right", "framing": "medium", "target": "set"}, "actors": [{"id": "leo", "spot": "left", "facing": "right", "emotion": "shocked", "action": "shadow_act", "tint": null}, {"id": "ivy", "spot": "right", "facing": "left", "emotion": "scared", "action": "point", "tint": null}], "props": [{"id": "case", "type": "suitcase", "spot": "center", "color": "#b0413e", "scale": 1.0}], "effect": "none"}, {"set": "forest", "time": "night", "camera": {"move": "push_in", "framing": "medium", "target": "g"}, "actors": [{"id": "ivy", "spot": "left", "facing": "right", "emotion": "shocked", "action": "point", "tint": null}], "props": [{"id": "g", "type": "gate", "spot": "center", "color": "#444a55", "scale": 1.2}], "effect": "dark_vignette"}, {"set": "forest", "time": "night", "camera": {"move": "orbit", "framing": "wide", "target": "g"}, "actors": [{"id": "mom", "spot": "center", "facing": "camera", "emotion": "sad", "action": "shadow_act", "tint": null}], "props": [{"id": "g", "type": "gate", "spot": "back_left", "color": "#444a55", "scale": 1.2}], "effect": "fog"}, {"set": "forest", "time": "night", "camera": {"move": "push_in", "framing": "close", "target": "mom"}, "actors": [{"id": "mom", "spot": "center", "facing": "camera", "emotion": "crying", "action": "shadow_act", "tint": null}], "props": [], "effect": "none"}, {"set": "forest", "time": "sunset", "camera": {"move": "static", "framing": "close", "target": "ivy"}, "actors": [{"id": "ivy", "spot": "center", "facing": "camera", "emotion": "happy", "action": "idle", "tint": null}], "props": [], "effect": "sparkle"}, {"set": "forest", "time": "sunset", "camera": {"move": "pull_out", "framing": "wide", "target": "set"}, "actors": [{"id": "leo", "spot": "left", "facing": "camera", "emotion": "happy", "action": "cheer", "tint": null}, {"id": "mom", "spot": "center", "facing": "camera", "emotion": "crying", "action": "wave", "tint": null}, {"id": "ivy", "spot": "right", "facing": "camera", "emotion": "happy", "action": "cheer", "tint": null}], "props": [{"id": "case", "type": "suitcase", "spot": "front_right", "color": "#b0413e", "scale": 1.0}], "effect": "sparkle"}]}]==], [==[-- LocalScript: plays the story against a clock. Green flash = start, red flash = end (used to cut the recording).
local Http, RS, Run, Lighting = game:GetService("HttpService"), game:GetService("ReplicatedStorage"), game:GetService("RunService"), game:GetService("Lighting")
local data = Http:JSONDecode(RS.SBT.Data.Value)
local sets, rigs = RS.SBT.Sets, RS.SBT.Rigs
local shown   -- the set on stage; the others wait in storage, because streaming drops far-away parts
RS.SBT.Props.Parent = workspace
local cam = workspace.CurrentCamera
pcall(function() game.StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.All, false) end)
pcall(function() game.StarterGui:SetCore("TopbarEnabled", false) end)

local gui = Instance.new("ScreenGui"); gui.IgnoreGuiInset = true; gui.DisplayOrder = 99; gui.Parent = game.Players.LocalPlayer:WaitForChild("PlayerGui")
local cover = Instance.new("Frame"); cover.Size = UDim2.fromScale(1, 1); cover.BorderSizePixel = 0; cover.BackgroundColor3 = Color3.new(); cover.Parent = gui

local rad, sin, abs = math.rad, math.sin, math.abs
local SPOT = {left = {-2.5, 0}, center = {0, 0}, right = {2.5, 0}, back_left = {-2.7, -3}, back_right = {2.7, -3}, front_left = {-2.6, 1.6}, front_right = {2.6, 1.6}}
local TIME = {
	day = {13.5, 2, Color3.fromRGB(140, 140, 150), Color3.fromRGB(199, 215, 235)}, sunset = {17.4, 1.3, Color3.fromRGB(130, 100, 115), Color3.fromRGB(255, 170, 140)}, night = {18.9, .5, Color3.fromRGB(95, 100, 150), Color3.fromRGB(70, 80, 150)}}

-- faces: flat shapes on a thin plate in front of the head
local FACE = { -- eye height, pupil size, brow tilt, brow y, mouth, tears
	neutral = {.34, .5, 0, .2, "flat"}, happy = {.34, .55, 0, .16, "smile"}, sad = {.3, .55, -14, .2, "frown"}, scared = {.42, .3, -14, .12, "open"},
	angry = {.26, .5, 18, .24, "frown"}, shocked = {.44, .3, 0, .08, "open"}, smug = {.18, .7, 8, .24, "smile"}, crying = {.3, .6, -16, .18, "frown", true},
	suspicious = {.16, .7, 12, .26, "flat"}, laughing = {.08, 0, 0, .18, "grin"}}
local INK = Color3.fromRGB(25, 20, 28)
local function box(parent, x, y, w, h, color, round, rot)
	local f = Instance.new("Frame"); f.AnchorPoint = Vector2.new(.5, .5); f.Position = UDim2.fromScale(x, y); f.Size = UDim2.fromScale(w, h)
	f.BackgroundColor3 = color; f.BorderSizePixel = 0; f.Rotation = rot or 0; f.Parent = parent
	if round then local c = Instance.new("UICorner"); c.CornerRadius = UDim.new(round, 0); c.Parent = f end
	return f
end
local function arc(parent, y, up)   -- half of a ring, clipped
	local clip = box(parent, .5, y, .34, .13, INK); clip.BackgroundTransparency = 1; clip.ClipsDescendants = true
	local ring = box(clip, .5, up and 1 or 0, .86, 1.7, INK, 1); ring.BackgroundTransparency = 1
	local s = Instance.new("UIStroke"); s.Thickness = 9; s.Color = INK; s.Parent = ring
end
local function setFace(rig, emotion)
	local g = rig:FindFirstChild("FacePlate", true).Gui; g:ClearAllChildren()
	local f = FACE[emotion] or FACE.neutral
	for _, side in {-1, 1} do
		local x = .5 + side * .2
		local eye = box(g, x, .42, .2, f[1], Color3.new(1, 1, 1), .5)
		if f[2] > 0 then
			local s = Instance.new("UIStroke"); s.Thickness = 5; s.Color = INK; s.Parent = eye
			box(g, x, .43, .2 * f[2], math.min(f[1] * .8, .2 * f[2] * 1.25), INK, .5)
			box(g, x - .02, .39, .04, .04, Color3.new(1, 1, 1), .5)
		else eye.BackgroundColor3 = INK end
		box(g, x, f[4], .24, .055, INK, .4, -side * f[3])
		if f[6] then box(g, x, .72, .06, .3, Color3.fromRGB(110, 190, 255), .5) end
	end
	if f[5] == "flat" then box(g, .5, .75, .24, .045, INK, .5)
	elseif f[5] == "smile" then arc(g, .74, false)
	elseif f[5] == "frown" then arc(g, .74, true)
	elseif f[5] == "open" then box(g, .5, .77, .16, .2, Color3.fromRGB(95, 25, 35), .5)
	else box(g, .5, .75, .36, .2, Color3.fromRGB(95, 25, 35), .4); box(g, .5, .69, .3, .06, Color3.new(1, 1, 1), .3) end
end

local function blacken(rig)
	for _, d in rig:GetDescendants() do
		if d:IsA("BasePart") then d.Color = Color3.fromRGB(10, 8, 18); d.Material = Enum.Material.SmoothPlastic; d.CastShadow = false
			if d:IsA("MeshPart") then d.TextureID = "" end
		elseif d:IsA("SpecialMesh") then d.TextureId = ""; d.VertexColor = Vector3.zero
		elseif d:IsA("Decal") or d:IsA("Shirt") or d:IsA("Pants") or d:IsA("SurfaceAppearance") then d:Destroy() end
	end
	local g = rig:FindFirstChild("FacePlate", true).Gui; g:ClearAllChildren()
	for _, s in {-1, 1} do box(g, .5 + s * .2, .42, .15, .24, Color3.new(1, 1, 1), .5) end
end

local JOINTS = {"Right Shoulder", "Left Shoulder", "Right Hip", "Left Hip", "Neck", "RootJoint"}
local function spawnRig(id, scale)
	local r = rigs[id]:Clone(); r:ScaleTo(scale); r.Parent = workspace
	local j = {}
	for _, n in JOINTS do j[n] = r:FindFirstChild(n, true) end
	return {model = r, joints = j}
end
-- arms and legs swing forward for positive angles
local function pose(a, ra, la, rl, ll, nod, turn, lean)
	local j = a.joints
	j["Right Shoulder"].Transform = CFrame.Angles(0, 0, ra); j["Left Shoulder"].Transform = CFrame.Angles(0, 0, -la)
	j["Right Hip"].Transform = CFrame.Angles(0, 0, rl); j["Left Hip"].Transform = CFrame.Angles(0, 0, -ll)
	j["Neck"].Transform = CFrame.Angles(-(nod or 0), 0, turn or 0); j["RootJoint"].Transform = CFrame.Angles(lean or 0, 0, 0)
end
local function act(a, name, t, ph)
	local s = sin(t * 2.2 + ph)
	if name == "walk" then local w = sin(t * 9 + ph) * .8; pose(a, -w, w, w, -w, 0, 0, 0)
	elseif name == "cower" then pose(a, 2.1 + s * .05, 2.1, 0, 0, -.25 + sin(t * 30) * .02, 0, .12)
	elseif name == "point" then pose(a, 1.55 + s * .05, .05, 0, 0, 0, 0, 0)
	elseif name == "wave" then pose(a, 2.75 + sin(t * 10) * .3, .05, 0, 0, 0, 0, 0)
	elseif name == "cheer" then pose(a, 2.9 + sin(t * 9) * .25, 2.9 - sin(t * 9) * .25, 0, 0, .1, 0, 0)
	elseif name == "sit" then pose(a, .7, .7, 1.55, 1.55, sin(t * 12) * .06, 0, 0)
	elseif name == "dance" then local w = sin(t * 7); pose(a, 1.6 + w * 1.2, 1.6 - w * 1.2, w * .4, -w * .4, 0, w * .3, 0)
	else pose(a, s * .06, -s * .06, 0, 0, s * .03, 0, 0) end
end

local live = {}
local function clear() for _, a in live do a.model:Destroy() end; live = {} end

local function begin(i)
	clear()
	local shot = data.shots[i]
	local set = shown and shown.Name == shot.set and shown or sets[shot.set]
	if set ~= shown then if shown then shown.Parent = sets end; set.Parent = workspace; shown = set end
	local origin = set.PrimaryPart.CFrame
	local tm = TIME[shot.time]
	Lighting.ClockTime, Lighting.Brightness, Lighting.Ambient, Lighting.OutdoorAmbient = tm[1], tm[2], tm[3], tm[3]
	local fog = Lighting:FindFirstChildOfClass("Atmosphere"); if fog then fog.Density = shot.effect == "fog" and .45 or .3; fog.Color = tm[4]; fog.Decay = tm[4]; fog.Haze = shot.time == "night" and 1.5 or .5 end
	for _, p in workspace.Props:GetChildren() do p:PivotTo(CFrame.new(0, -500, 0)) end
	local pos, xs, focus = {}, {}, nil
	for _, a in shot.actors do pos[a.id] = SPOT[a.spot] end
	for _, p in shot.props do
		local s, model = SPOT[p.spot], workspace.Props:FindFirstChild(p.type)
		local z = p.type == "gate" and -4.5 or s[2]
		if model then model:PivotTo(origin * CFrame.new(s[1] + (p.type == "gate" and 0 or 0), 0, z)) end
		table.insert(xs, p.type == "gate" and 0 or s[1]); if p.id == shot.camera.target then focus = {s[1], z} end
	end
	for k, a in shot.actors do
		local s, scale = SPOT[a.spot], data.cast[a.id].scale
		local yaw = 0   -- 0 = towards the camera
		if a.facing == "away" then yaw = math.pi elseif a.facing == "left" then yaw = -.95 elseif a.facing == "right" then yaw = .95
		elseif pos[a.facing] then yaw = pos[a.facing][1] > s[1] and .95 or -.95 end
		local r = spawnRig(a.id, scale); setFace(r.model, a.emotion)
		r.action, r.phase, r.walk = a.action == "shadow_act" and "idle" or a.action, k * 1.7, a.action == "walk"
		local seat = a.action == "sit" and -1.0 or 0
		r.base = origin * CFrame.new(s[1], (3 + seat) * scale, s[2]) * CFrame.Angles(0, math.pi + yaw, 0)
		table.insert(live, r); table.insert(xs, s[1]); if a.id == shot.camera.target then focus = {s[1], s[2], scale} end
		if a.action == "shadow_act" then
			local d = spawnRig(a.id, scale * 1.3); blacken(d.model)
			local side = s[1] > 0 and -1 or 1
			d.action, d.phase = #shot.actors > 1 and "point" or (i % 2 == 1 and "dance" or "wave"), 0
			d.base = origin * CFrame.new(s[1] + side * (shot.camera.framing == "close" and 2 or 2.7), 3 * scale * 1.3, s[2] - 2.6) * CFrame.Angles(0, math.pi, 0)
			table.insert(live, d); if shot.camera.framing ~= "close" then table.insert(xs, s[1] + side * 2.7) end
		end
	end
	local lo, hi = 99, -99
	for _, x in xs do lo, hi = math.min(lo, x), math.max(hi, x) end
	local close = shot.camera.framing == "close" and focus
	local width = close and 4.6 or math.max(hi - lo + 4.4, shot.camera.framing == "wide" and 9 or 7)
	local cx = close and focus[1] or (lo + hi) / 2
	local cz = close and focus[2] or 0
	local dist = width / 2 / (math.tan(rad(25)) * 9 / 16)
	local h = close and 4.3 * (focus[3] or 1) or 3.4
	return {shot = shot, origin = origin, cx = cx, cz = cz, dist = dist, h = h, t0 = data.times[i][1], t1 = data.times[i][2]}
end

local function frame(c, t)
	local lt = t - c.t0; local u = math.clamp(lt / (c.t1 - c.t0), 0, 1); local mv = c.shot.camera.move
	local d, x, ang = c.dist, 0, 0
	if mv == "push_in" then d *= 1.12 - .17 * u elseif mv == "pull_out" then d *= .95 + .17 * u
	elseif mv == "pan_left" then x = 1 - 2 * u elseif mv == "pan_right" then x = 2 * u - 1 elseif mv == "orbit" then ang = rad(-14 + 28 * u) end
	local pop = lt < .15 and 1.05 - lt / 3 or 1
	local target = c.origin * Vector3.new(c.cx + x * .6, c.h, c.cz)
	local eye = c.origin * (Vector3.new(c.cx + x * .6 + math.sin(ang) * d, c.h + 1.2 + sin(t * .9) * .05, c.cz + math.cos(ang) * d * pop))
	cam.CameraType = Enum.CameraType.Scriptable; cam.FieldOfView = 50; cam.CFrame = CFrame.lookAt(eye, target)
	for _, a in live do
		local walk = a.walk and CFrame.new(0, abs(sin(t * 9)) * .12, -(lt - (c.t1 - c.t0) / 2) * 1.2) or CFrame.new()
		local jump = a.action == "cheer" and CFrame.new(0, abs(sin(t * 5 + a.phase)) * .5, 0) or CFrame.new()
		a.model:PivotTo(a.base * walk * jump)
		act(a, a.action, t, a.phase)
	end
end

game:GetService("ContentProvider"):PreloadAsync({rigs, sets, workspace.Props})
local c
for i = 1, #data.shots do c = begin(i); frame(c, data.times[i][1]); task.wait(.35) end   -- warm-up: lights and textures are ready before the take
c = begin(1); frame(c, 0)
task.wait(2)
cover.BackgroundColor3 = Color3.new(0, 1, 0); task.wait(1)
local start, i = os.clock(), 1
cover.Visible = false
local conn; conn = Run.PreSimulation:Connect(function()
	local t = os.clock() - start
	if t >= data.duration then
		conn:Disconnect(); cover.BackgroundColor3 = Color3.new(1, 0, 0); cover.Visible = true; print("SBT finished"); return
	end
	while i < #data.shots and t >= data.times[i + 1][1] do i += 1; c = begin(i) end
	frame(c, t)
end)
]==]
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

