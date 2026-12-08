const express = require('express');
const Hub = require('../models/Hub');
const authGuard = require('../middleware/authGuard');
const authorize = require('../middleware/authorize');
const { cache, HUB_CACHE_KEY } = require('../cache/hubCache');

const router = express.Router();

// GET /api/v1/hubs  — cached
router.get('/', async (req, res, next) => {
  try {
    const cached = cache.get(HUB_CACHE_KEY);
    if (cached) {
      res.set('X-Cache', 'HIT');
      return res.json({ success: true, data: cached });
    }

    const hubs = await Hub.find();
    cache.set(HUB_CACHE_KEY, hubs);
    res.set('X-Cache', 'MISS');
    res.json({ success: true, data: hubs });
  } catch (err) {
    next(err);
  }
});

// PATCH /api/v1/hubs/:id  — agent only, invalidates cache
router.patch('/:id', authGuard, authorize('agent', 'admin'), async (req, res, next) => {
  try {
    const hub = await Hub.findById(req.params.id);
    if (!hub) return res.status(404).json({ success: false, message: 'Hub not found' });

    hub.isOperational = !hub.isOperational;
    await hub.save();

    cache.del(HUB_CACHE_KEY);

    res.json({ success: true, data: hub });
  } catch (err) {
    next(err);
  }
});

module.exports = router;
