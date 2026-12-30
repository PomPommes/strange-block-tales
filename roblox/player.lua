-- LocalScript: plays the story against a clock. Green flash = start, red flash = end (used to cut the recording).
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
