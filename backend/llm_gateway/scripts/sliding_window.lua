-- sliding_window.lua
-- Enhanced sliding window counter with weighted increments (for TPM counting).
--
-- Uses two half-windows and interpolation for smooth rate calculation.
--
-- KEYS[1] = counter key prefix (actual keys: {prefix}:curr, {prefix}:prev)
-- ARGV[1] = window_seconds    (full window duration)
-- ARGV[2] = max_count         (maximum allowed in the window)
-- ARGV[3] = increment         (amount to add, default 1 for RPM, >1 for TPM)
-- ARGV[4] = now               (current Unix timestamp as float)
--
-- Returns: {allowed (0/1), current_count, remaining, reset_at}

local prefix         = KEYS[1]
local window_seconds = tonumber(ARGV[1])
local max_count      = tonumber(ARGV[2])
local increment      = tonumber(ARGV[3])
local now            = tonumber(ARGV[4])

local half_window = window_seconds / 2

-- Determine current and previous window slots.
local current_slot = math.floor(now / half_window)
local curr_key     = prefix .. ":" .. current_slot
local prev_key     = prefix .. ":" .. (current_slot - 1)

-- Read counters.
local curr_count = tonumber(redis.call("GET", curr_key) or "0")
local prev_count = tonumber(redis.call("GET", prev_key) or "0")

-- Interpolation: weight the previous window by how far we are into
-- the current half-window.
local elapsed_in_slot = now - (current_slot * half_window)
local weight          = 1.0 - (elapsed_in_slot / half_window)

local estimated = math.floor(prev_count * weight) + curr_count

-- Check limit.
local allowed   = 0
local remaining = math.max(0, max_count - estimated)

if estimated + increment <= max_count then
    allowed = 1
    -- Atomically increment the current window.
    redis.call("INCRBY", curr_key, increment)
    -- Ensure keys expire.
    redis.call("EXPIRE", curr_key, window_seconds * 2)
    redis.call("EXPIRE", prev_key, window_seconds * 2)
    -- Recalculate remaining after increment.
    remaining = math.max(0, max_count - (estimated + increment))
end

-- Reset timestamp: end of the current full window.
local reset_at = (current_slot + 1) * half_window

return {allowed, estimated + (allowed == 1 and increment or 0), remaining, tostring(reset_at)}
