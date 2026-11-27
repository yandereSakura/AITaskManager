const jwt = require('jsonwebtoken');

// В production секрет обязателен: без него токены можно подделать
if (process.env.NODE_ENV === 'production' && !process.env.JWT_SECRET) {
  throw new Error('JWT_SECRET не задан');
}

const JWT_SECRET = process.env.JWT_SECRET || 'dev-secret-change-me';

// Проверка полного токена (после пароля и MFA-кода)
function requireAuth(req, res, next) {
  const token = (req.headers.authorization || '').replace('Bearer ', '');

  try {
    const payload = jwt.verify(token, JWT_SECRET);

    // Токен первого шага входа не подходит
    if (payload.step) throw new Error('pre-auth token');

    req.user = payload;
    next();
  } catch {
    res.status(401).json({ error: 'Не авторизован' });
  }
}

// Проверка роли пользователя
function requireRole(...roles) {
  return (req, res, next) => {
    if (!req.user || !roles.includes(req.user.role)) {
      return res.status(403).json({ error: 'Доступ запрещён' });
    }

    next();
  };
}

module.exports = { requireAuth, requireRole };