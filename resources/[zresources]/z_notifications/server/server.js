const RES = 'z_notifications';
const key = `z:$z_notifications:active`;
const rateLimits = new Map();

function throttle(src, k, limit, windowMs) {
  const now = GetGameTimer();
  if (!rateLimits.has(src)) rateLimits.set(src, new Map());
  const bucket = rateLimits.get(src);
  const rec = bucket.get(k) || { count: 0, windowStart: now };
  if (now - rec.windowStart > windowMs) {
    rec.count = 0;
    rec.windowStart = now;
  }
  rec.count += 1;
  bucket.set(k, rec);
  return rec.count <= limit;
}

onNet(`z_$z_notifications:server:action`, (payload) => {
  const src = global.source;
  if (!throttle(src, 'action', 5, 10000)) {
    DropPlayer(String(src), 'Rate limit exceeded.');
    return;
  }
  const p = Player(Number(src));
  if (!p) return;
  const newState = payload && payload.state === true;
  p.state.set(key, newState, true);
  emitNet(`z_$z_notifications:client:sync`, src, newState);
});

exports(`server_$z_notifications_isActive`, (playerId) => {
  const p = Player(Number(playerId));
  if (!p) return false;
  return p.state && p.state[key] === true;
});
