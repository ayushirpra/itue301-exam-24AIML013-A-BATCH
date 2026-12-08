const mongoose = require('mongoose');

const STATUS_SEQUENCE = ['booked', 'picked_up', 'in_transit', 'out_for_delivery', 'delivered'];

const parcelSchema = new mongoose.Schema({
  trackingId: { type: String, unique: true },
  customerId: { type: mongoose.Schema.Types.ObjectId, ref: 'Customer', required: true },
  originHubId: { type: mongoose.Schema.Types.ObjectId, ref: 'Hub', required: true },
  destinationCity: { type: String, required: true, trim: true },
  weightKg: { type: Number, min: 0.1, max: 30, required: true },
  serviceType: { type: String, enum: ['standard', 'express'], default: 'standard' },
  charge: { type: Number, min: 0 },
  status: {
    type: String,
    enum: [...STATUS_SEQUENCE, 'cancelled'],
    default: 'booked'
  }
}, { timestamps: true });

parcelSchema.index({ customerId: 1, createdAt: -1 });

parcelSchema.pre('save', function (next) {
  if (!this.trackingId) {
    this.trackingId = 'SWP' + Date.now() + Math.floor(Math.random() * 1000);
  }
  next();
});

parcelSchema.statics.STATUS_SEQUENCE = STATUS_SEQUENCE;

module.exports = mongoose.model('Parcel', parcelSchema);
