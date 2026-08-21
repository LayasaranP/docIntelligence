-- budget_counter.lua
-- Atomic budget increment with cap check in a single round-trip.
--
-- KEYS[1] = budget counter key (e.g. "gw:budget:tenant_123:daily:20260821")
-- ARGV[1] = amount            (USD cost to add, as float string)
-- ARGV[2] = limit             (maximum USD allowed)
-- ARGV[3] = ttl_seconds       (key TTL for auto-expiry)
--
-- Returns: {allowed (0/1), current_spend (string), limit (string), reset_at}

local key          = KEYS[1]
local amount       = tonumber(ARGV[1])
local limit        = tonumber(ARGV[2])
local ttl_seconds  = tonumber(ARGV[3])

-- Read current spend.
local current = tonumber(redis.call("GET", key) or "0")

local new_total = current + amount
local allowed   = 0

if new_total <= limit then
    allowed = 1
    redis.call("INCRBYFLOAT", key, amount)

    -- Set TTL only on first write (when current was 0 and key is new).
    local key_ttl = redis.call("TTL", key)
    if key_ttl == -1 then
        redis.call("EXPIRE", key, ttl_seconds)
    end

    current = new_total
end

-- Compute reset: remaining TTL.
local remaining_ttl = redis.call("TTL", key)
if remaining_ttl < 0 then
    remaining_ttl = ttl_seconds
end
local reset_at = tonumber(ARGV[4] or "0") + remaining_ttl

return {allowed, tostring(current), tostring(limit), tostring(reset_at)}
