const express = require('express');
const pool = require('../db/pool');
const { requireAuth, requireRole } = require('../middleware/auth');

const router = express.Router();

// Все маршруты администратора требуют авторизации и роли admin
router.use(requireAuth, requireRole('admin'));

// Получение списка пользователей
router.get('/users', async (req, res) => {
  try {
    const result = await pool.query(
      'SELECT id, username, role, created_at FROM users ORDER BY id'
    );

    res.json(result.rows);
  } catch (err) {
    res.status(500).json({ error: 'Внутренняя ошибка сервера' });
  }
});

// Получение статистики задач
router.get('/stats', async (req, res) => {
  try {
    const result = await pool.query(
      'SELECT status, COUNT(*)::int AS count FROM tasks GROUP BY status'
    );

    res.json(result.rows);
  } catch (err) {
    res.status(500).json({ error: 'Внутренняя ошибка сервера' });
  }
});

module.exports = router;