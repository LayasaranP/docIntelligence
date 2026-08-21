-- token_bucket.lua
-- Atomic distributed token bucket rate limiter.
--
-- KEYS[1] = bucket key (e.g. "gw:rl:tpm:tenant_123")
-- ARGV[1] = capacity          (max tokens in the bucket)
-- ARGV[2] = refill_rate       (tokens added per refill)
-- ARGV[3] = refill_interval   (seconds between refills)
-- ARGV[4] = requested         (tokens to consume)
-- ARGV[5] = now               (current Unix timestamp as float)
--
-- Returns: {allowed (0/1), remaining, reset_at}

local key             = KEYS[1]
local capacity        = tonumber(ARGV[1])
local refill_rate     = tonumber(ARGV[2])
local refill_interval = tonumber(ARGV[3])
local requested       = tonumber(ARGV[4])
local now             = tonumber(ARGV[5])

-- Retrieve current bucket state.
local bucket = redis.call("HMGET", key, "tokens", "last_refill")

local tokens      = tonumber(bucket[1])
local last_refill = tonumber(bucket[2])

-- Initialise on first access.
if tokens == nil then
    tokens      = capacity
    last_refill = now
end

-- Calculate refill.
local elapsed       = math.max(0, now - last_refill)
local refills       = math.floor(elapsed / refill_interval)
local tokens_to_add = refills * refill_rate

if tokens_to_add > 0 then
    tokens      = math.min(capacity, tokens + tokens_to_add)
    last_refill = last_refill + (refills * refill_interval)
end

-- Attempt to consume.
local allowed   = 0
local remaining = tokens

if tokens >= requested then
    tokens    = tokens - requested
    remaining = tokens
    allowed   = 1
end

-- Persist state.
redis.call("HMSET", key, "tokens", tokens, "last_refill", last_refill)
-- Expire key after 2× refill interval to clean up inactive buckets.
redis.call("EXPIRE", key, refill_interval * 2)

-- Compute reset time (when the next refill will occur).
local reset_at = last_refill + refill_interval

return {allowed, remaining, tostring(reset_at)}
