const mongoose = require('mongoose');

const hubSchema = new mongoose.Schema({
  name: { type: String, required: true, trim: true },
  city: { type: String, required: true, trim: true },
  pincode: {
    type: String,
    validate: {
      validator: (v) => /^\d{6}$/.test(v),
      message: 'Pincode must be a 6-digit number'
    }
  },
  isOperational: { type: Boolean, default: true }
}, { timestamps: true });

module.exports = mongoose.model('Hub', hubSchema);
