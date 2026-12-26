-- BMW M5 in place of the Jugular: puts its carbon ducktail, exhaust tips on when those places are empty.
-- Whatever you pick in a mod shop stays; taking it off brings these back.
local call = vise.native.call
local SPOILER = 0x8CB81681
local LIPS = { [string.upper(vise.mm3_64("jugular"))] = 0xA795A526 }
-- the M5's ducktail is carbon: the shop's own gloss carbon finish for spoilers, unless another finish is on already
local FINISH, CARBON = 0x1B5879F1, 0x6E9EE3B3 -- a new car has 2128BE35 there, body colour
-- the ducktail and the four real ones in the shop's wing places (swan neck, M5 CS, M Performance Pro, M Performance lip)
local CARBON_LIP = { [0xA795A526] = true, [0x4307320A] = true, [0x78F39DE2] = true, [0xCACD4180] = true, [0x955F56B9] = true,
    [0x4B8E2128] = true, [0xEDBA32DA] = true } -- the M2's ducktail, number now and on M2s registered earlier
-- the M2's exhaust trim in carbon (M2 CS look) is one of its shop diffusers; it takes the spoiler finish and is put on when no other diffuser is
local DIFFUSER, TRIM, OLD_TRIM = 0xE646752C, 0x5552E8B8, 0xF054D576
local M2 = string.upper(vise.mm3_64("cypher"))
local trims = {}
-- exhausts: the game's own tips in the game's own metal, fitted to both cars. Round steel ones go on when the slot is empty;
-- another one from the shop stays. The BMWs' first tips hide by themselves as soon as one of these is on.
local function read(...)
    local ok, a = pcall(call, ...)
    if ok then return a end
    return nil
end
local EXHAUST = 0x80116E55
local M5 = string.upper(vise.mm3_64("jugular"))
local PIPES = { [M5] = 0x5D677F34 }
local piped, pipes_told = {}, 0
local function pipes(car, model)
    local on = read("VEHICLE::_GET_CURRENT_MOD_ITEM_IN_SLOT_ON_VEHICLE", "h,u32->u32", car, EXHAUST)
    if on == nil then return end
    if on ~= 0 and on ~= EXHAUST then piped[car] = nil return end
    if (piped[car] or 0) >= 4 then return end
    piped[car] = (piped[car] or 0) + 1
    read("0xF8D9720AB9633C40", "h,u32,i32->", car, PIPES[model], 0)
    if pipes_told < 12 then
        pipes_told += 1
        vise.log(string.format("BmwPartsM5: exhaust tips put on %s (slot said %X)", car, on))
    end
end
-- the shop calls all of these "Painted" or "Body Color": a car saved with any of them gets the carbon too
local PAINTED = {}
for _, p in { 0x2128BE35, 0x2CCD5AEA, 0x319BFE19, 0x353448B5, 0x3A5E7F0C, 0x416805AB, 0x41CCD5C2, 0x6CA5C600, 0x751EFA9C, 0x7AB5B49C, 0x8B1EA617, 0x8F6C99F0, 0xB0CE883C, 0xFA62E35F } do PAINTED[p] = true end
local tries, dressed, wait, told = {}, {}, 0, 0
local noted, notes = {}, 0 -- one line per car and state: says why a car was left alone
local function care(car)
    if type(car) ~= "string" or vise.native.handle_valid(car) ~= true then return end
    local model = read("ENTITY::GET_ENTITY_MODEL", "h->u64", car)
    local lip = model and LIPS[string.upper(tostring(model))]
    if not lip then return end
    pipes(car, string.upper(tostring(model)))
    if (tries[car] or 0) >= 4 then return end
    local now = read("VEHICLE::_GET_CURRENT_MOD_ITEM_IN_SLOT_ON_VEHICLE", "h,u32->u32", car, SPOILER)
    if now == nil then return end
    local carbon = CARBON_LIP[now]
    if string.upper(tostring(model)) == M2 then
        local under = read("VEHICLE::_GET_CURRENT_MOD_ITEM_IN_SLOT_ON_VEHICLE", "h,u32->u32", car, DIFFUSER)
        if under == 0 or under == DIFFUSER then
            if (trims[car] or 0) < 4 then
                trims[car] = (trims[car] or 0) + 1
                read("0xF8D9720AB9633C40", "h,u32,i32->", car, TRIM, 0)
            end
        elseif under == TRIM or under == OLD_TRIM then
            trims[car] = nil
            carbon = true
            now = now == SPOILER and 0 or now
        end
    end
    if notes < 24 and noted[car .. now] == nil then
        noted[car .. now] = true
        notes += 1
        local f = read("VEHICLE::_GET_CURRENT_MOD_ITEM_IN_SLOT_ON_VEHICLE", "h,u32->u32", car, FINISH)
        vise.log(string.format("BmwPartsM5: car %s spoiler %X finish %s", car, now, f and string.format("%X", f) or "unreadable"))
    end
    local key = car .. (carbon and not CARBON_LIP[now] and "trim" or now)
    if carbon and (dressed[key] or 0) < 4 then
        local f = read("VEHICLE::_GET_CURRENT_MOD_ITEM_IN_SLOT_ON_VEHICLE", "h,u32->u32", car, FINISH)
        if f == 0 or f == FINISH or PAINTED[f] then
            dressed[key] = (dressed[key] or 0) + 1
            read("0xF8D9720AB9633C40", "h,u32,i32->", car, CARBON, 0)
            if told < 12 then
                told += 1
                vise.log(string.format("BmwPartsM5: carbon finish put on (slot said %X)", f))
            end
        elseif f then
            dressed[key] = 4 -- it has a finish: from now on this car's owner decides
        end
    end
    if now ~= 0 and now ~= SPOILER then tries[car] = nil return end
    tries[car] = (tries[car] or 0) + 1 -- a car that does not take the part is left alone after four tries
    read("0xF8D9720AB9633C40", "h,u32,i32->", car, lip, 0)
    if told < 12 then
        told += 1
        vise.log(string.format("BmwPartsM5: stock lip put on (slot said %X)", now))
    end
end
-- never ask for the list of all cars (World.get_all_vehicles): that one call holds the game up for 133 ms
vise.on_tick(function(dt)
    wait -= dt
    if wait > 0 then return end
    wait = 0.4
    local ped = read("PLAYER::PLAYER_PED_ID", "->h")
    if not ped then return end
    -- inside a building (mod shop, spray shop, garage) the car is left alone: the shop takes parts off and on for its preview
    local room = read("INTERIOR::GET_INTERIOR_FROM_ENTITY", "h->i32", ped)
    if type(room) == "number" and room ~= 0 then return end
    local seen = {} -- the same car can come from all three places: once is enough
    local function once(car)
        if type(car) ~= "string" or seen[car] then return end
        seen[car] = true
        care(car)
    end
    once(read("PED::GET_VEHICLE_PED_IS_USING", "h,b->h", ped, false))
    once(read("PLAYER::GET_PLAYERS_LAST_VEHICLE", "->h"))
    local ok, x, y, z = pcall(call, "ENTITY::GET_ENTITY_COORDS", "h,b->v3", ped, true)
    if not ok or type(x) ~= "number" then return end
    for model in LIPS do once(read("VEHICLE::GET_CLOSEST_VEHICLE", "f32,f32,f32,f32,u64,i32->h", x, y, z, 80, model, 70)) end
end)
vise.log("BmwPartsM5: ready")
