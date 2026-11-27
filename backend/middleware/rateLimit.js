function rateLimit({ windowMs = 15 * 60 * 1000, max = 10 } = {}) {
  const hits = new Map();

  return (req, res, next) => {
    const now = Date.now();
    const rec = hits.get(req.ip);

    if (!rec || now > rec.resetAt) {
      hits.set(req.ip, {
        count: 1,
        resetAt: now + windowMs
      });
      return next();
    }

    rec.count++;

    if (rec.count > max) {
      res.set('Retry-After', Math.ceil((rec.resetAt - now) / 1000));

      return res.status(429).json({
        error: 'Слишком много попыток, попробуйте позже'
      });
    }

    next();
  };
}

module.exports = { rateLimit };