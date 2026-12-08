const express = require('express');
const mongoose = require('mongoose');
const Parcel = require('../models/Parcel');
const Hub = require('../models/Hub');
const authGuard = require('../middleware/authGuard');
const authorize = require('../middleware/authorize');
const validateParcel = require('../middleware/validateParcel');
const notifier = require('../events/notifier');
const Customer = require('../models/Customer');

const router = express.Router();

function calcCharge(weightKg, serviceType) {
  const base = 50 + 20 * weightKg;
  const charge = serviceType === 'express' ? base * 1.5 : base;
  return Math.round(charge);
}

// POST /api/v1/parcels  — customer only
router.post('/', authGuard, authorize('customer'), validateParcel, async (req, res, next) => {
  try {
    const { originHubId, destinationCity, weightKg, serviceType } = req.body;

    // Validate hub exists and is operational
    if (!mongoose.Types.ObjectId.isValid(originHubId)) {
      return res.status(400).json({ success: false, message: 'Invalid originHubId' });
    }
    const hub = await Hub.findById(originHubId);
    if (!hub) return res.status(404).json({ success: false, message: 'Hub not found' });
    if (!hub.isOperational) {
      return res.status(400).json({ success: false, message: 'Selected hub is not operational' });
    }

    const charge = calcCharge(parseFloat(weightKg), serviceType || 'standard');

    const parcel = await Parcel.create({
      customerId: req.user.id,
      originHubId,
      destinationCity: destinationCity.trim(),
      weightKg: parseFloat(weightKg),
      serviceType: serviceType || 'standard',
      charge
    });

    // Fetch customer email for notification
    const customer = await Customer.findById(req.user.id).select('email');

    // Fire-and-forget notification — do NOT await
    notifier.emit('parcel-booked', {
      trackingId: parcel.trackingId,
      destinationCity: parcel.destinationCity,
      email: customer ? customer.email : 'unknown'
    });

    res.status(201).json({ success: true, data: parcel });
  } catch (err) {
    next(err);
  }
});

// GET /api/v1/parcels/my  — customer only
router.get('/my', authGuard, authorize('customer'), async (req, res, next) => {
  try {
    const parcels = await Parcel.find({ customerId: req.user.id })
      .populate('originHubId', 'name city')
      .sort({ createdAt: -1 });
    res.json({ success: true, data: parcels });
  } catch (err) {
    next(err);
  }
});

// PATCH /api/v1/parcels/:id/cancel  — customer cancels own booked parcel
router.patch('/:id/cancel', authGuard, authorize('customer'), async (req, res, next) => {
  try {
    if (!mongoose.Types.ObjectId.isValid(req.params.id)) {
      return res.status(400).json({ success: false, message: 'Invalid parcel ID' });
    }

    const parcel = await Parcel.findById(req.params.id);
    if (!parcel) return res.status(404).json({ success: false, message: 'Parcel not found' });
    if (parcel.customerId.toString() !== req.user.id) {
      return res.status(403).json({ success: false, message: 'Not your parcel' });
    }
    if (parcel.status !== 'booked') {
      return res.status(400).json({ success: false, message: 'Only booked parcels can be cancelled' });
    }

    parcel.status = 'cancelled';
    await parcel.save();

    res.json({ success: true, data: parcel });
  } catch (err) {
    next(err);
  }
});

// PATCH /api/v1/parcels/:id/status  — agent advances status one step
router.patch('/:id/status', authGuard, authorize('agent', 'admin'), async (req, res, next) => {
  try {
    if (!mongoose.Types.ObjectId.isValid(req.params.id)) {
      return res.status(400).json({ success: false, message: 'Invalid parcel ID' });
    }

    const parcel = await Parcel.findById(req.params.id);
    if (!parcel) return res.status(404).json({ success: false, message: 'Parcel not found' });

    const seq = Parcel.STATUS_SEQUENCE;
    const idx = seq.indexOf(parcel.status);
    if (idx === -1 || idx >= seq.length - 1) {
      return res.status(400).json({ success: false, message: 'Parcel is already at final status or cancelled' });
    }

    parcel.status = seq[idx + 1];
    await parcel.save();

    res.json({ success: true, data: parcel });
  } catch (err) {
    next(err);
  }
});

module.exports = router;
