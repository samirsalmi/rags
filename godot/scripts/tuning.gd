# Every number worth arguing about, in one place.
#
# These are carried over from the browser prototype, where they already felt
# roughly right. The production plan says the demo gets tuned before anything
# else is built, so expect to change these a lot. Keep them here rather than
# scattered through the scripts.
#
# Speeds are in TILES PER SECOND. Multiply by MapData.TILE for pixels.

class_name Tuning
extends RefCounted

# --- player ---
const PLAYER_WALK := 4.2
const PLAYER_SNEAK := 1.7
## How long changing clothes takes, in seconds. You are helpless during it.
const CHANGE_TIME := 0.8
## Seconds between footstep sounds.
const STEP_INTERVAL_WALK := 0.28
const STEP_INTERVAL_SNEAK := 0.5
## Walking (not sneaking) makes noise guards can hear, this often and this far.
const NOISE_INTERVAL := 0.35
const NOISE_RADIUS := 3.5

# --- guards ---
const GUARD_PATROL := 1.5
const GUARD_INVESTIGATE := 2.4
const GUARD_RETURN := 1.6
## Half-angle of the vision cone, in radians. 0.72 rad is about 41 degrees,
## so the full cone is about 82 degrees.
const VISION_HALF_ANGLE := 0.72
## How far a guard sees, in tiles, normally and while the town is on edge.
const VISION_RANGE := 5.0
const VISION_RANGE_ALERT := 6.2
## Closer than this and they see you whatever way they are facing.
const VISION_POINT_BLANK := 0.8
## Seconds a guard pokes around where it last saw you before giving up.
const INVESTIGATE_LOOK_TIME := 3.0
## Seconds a guard pauses at each end of its patrol.
const PATROL_PAUSE := 1.2
## A posted guard turns to its next facing this often.
const POST_LOOK_INTERVAL := 2.2

# --- suspicion ---
## Suspicion runs 0..1. At 1 you are caught.
const SUS_BASE_RATE := 0.55
## Extra rate at point blank, falling to 0 at the edge of the cone.
const SUS_CLOSE_RATE := 1.1
## Suspicion bleeds away this fast when nobody can see you.
const SUS_DECAY := 0.28
## The hood slows suspicion to this fraction. The trade-off is that a hood is
## itself odd in some places, which is a milestone 2 problem.
const SUS_HOOD_FACTOR := 0.75
## One-off hits.
const SUS_SEEN_CHANGING := 0.6
const SUS_SEEN_HIDING := 0.5
const SUS_SEEN_THROWING := 0.2
## Seconds of being held before you are thrown out.
const CAUGHT_TIME := 1.2

# --- theft ---
## Seconds between taking the deed and the merchant noticing.
const ALARM_DELAY := 5.0
## How long the whole town stays on edge after an unwitnessed theft.
const ALERT_TIME := 30.0
## A guard who saw you in the yard this recently counts as a witness.
const WITNESS_WINDOW := 8.0

# --- pebbles ---
const THROW_COOLDOWN := 1.4
const THROW_FLIGHT_TIME := 0.5
## How far a pebble can travel, in tiles.
const THROW_RANGE := 5.0
## Guards within this many tiles of where it lands come to look.
const THROW_NOISE_RADIUS := 5.0
