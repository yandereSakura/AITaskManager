function ipAllowlist() {
  return (req, res, next) => {
    const allowed = (process.env.ALLOWED_IPS || '')
      .split(',')
      .map(s => s.trim())
      .filter(Boolean);

    // Если список разрешённых IP не задан, ограничение отключено
    if (allowed.length === 0) return next();

    const ip = (req.ip || '').replace('::ffff:', '');

    if (allowed.includes(ip)) return next();

    res.status(403).json({
      error: 'Доступ с этого IP-адреса запрещён'
    });
  };
}

module.exports = { ipAllowlist };