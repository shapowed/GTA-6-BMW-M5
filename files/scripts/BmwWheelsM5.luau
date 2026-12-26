-- BMW M5 (Jugular) and M2 (Cypher): the shop's Track Racing Setup brings wheels made for wider bodies.
-- This puts the wheels back level with the body once you drive; tyres, suspension, camber and engine tune of the setup stay.
local call = vise.native.call
local WIDTH, TRACK_REAR = 0xAFF34718, 0x7C20A488 -- slots
local KIT_WIDTH, KIT_TRACK = 0x8436FB70, 0x33224FEE -- what the setup puts there
local CARS = {
    -- the fit made for the M5's body: width front and rear, track front and rear
    [string.upper(vise.mm3_64("jugular"))] = { name = "M5", fit = { { 0x5B3D6626, 0x1B001D9B }, { 0x3E67C803, 0xCEBDCCBB }, { 0x45331854, 0x526EC2D0 }, { TRACK_REAR, 0x8344F032 } },
        -- the first fit was 2 cm in on each side; the user wanted the wheels slightly further out: 1 cm in. Only that old setting is changed, never one picked in the shop
        old = { { 0x45331854, 0x4ECB3B89, 0x526EC2D0 }, { TRACK_REAR, 0x67363815, 0x8344F032 } } },
    -- the M2 uses the Cypher's own wheel places
}
local function read(...)
    local ok, a = pcall(call, ...)
    if ok then return a end
    return nil
end
local function item(car, slot)
    local v = read("VEHICLE::_GET_CURRENT_MOD_ITEM_IN_SLOT_ON_VEHICLE", "h,u32->u32", car, slot)
    if v == slot then return nil end -- the game could not answer
    return v
end
local wait, tries, last = 0, 0, nil
vise.on_tick(function(dt)
    wait -= dt
    if wait > 0 then return end
    wait = 0.5
    local ped = read("PLAYER::PLAYER_PED_ID", "->h")
    local car = ped and read("PED::GET_VEHICLE_PED_IS_USING", "h,b->h", ped, false)
    if type(car) ~= "string" or vise.native.handle_valid(car) ~= true then return end
    if car ~= last then last, tries = car, 0 end
    local model = read("ENTITY::GET_ENTITY_MODEL", "h->u64", car)
    local own = model and CARS[string.upper(tostring(model))]
    if not own or tries >= 5 or (read("ENTITY::GET_ENTITY_SPEED", "h->f32", car) or 0) < 1 then return end
    local wide, out = item(car, WIDTH) == KIT_WIDTH, item(car, TRACK_REAR) == KIT_TRACK
    local moved = false
    for _, o in own.old do
        if item(car, o[1]) == o[2] then
            read("0xBAF45734DD937C4E", "h,u32->", car, o[2])
            read("0xF8D9720AB9633C40", "h,u32,i32->", car, o[3], 0)
            moved = true
        end
    end
    if moved then
        tries += 1
        vise.log(string.format("BmwWheelsM5: %s wheels 1 cm further out (try %d)", own.name, tries))
        return
    end
    if not wide and not out then tries = 0 return end
    tries += 1
    if wide then read("0xBAF45734DD937C4E", "h,u32->", car, KIT_WIDTH) end
    if out then read("0xBAF45734DD937C4E", "h,u32->", car, KIT_TRACK) end
    for _, f in own.fit do
        local cur = item(car, f[1])
        if cur ~= f[2] then
            if cur and cur > 0 then read("0xBAF45734DD937C4E", "h,u32->", car, cur) end
            read("0xF8D9720AB9633C40", "h,u32,i32->", car, f[2], 0)
        end
    end
    vise.log(string.format("BmwWheelsM5: %s wheels put level (try %d)", own.name, tries))
end)
vise.log("BmwWheelsM5: ready")
