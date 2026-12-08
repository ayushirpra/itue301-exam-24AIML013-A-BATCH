function validateParcel(req, res, next) {
  const { originHubId, destinationCity, weightKg, serviceType } = req.body;

  if (!originHubId) return res.status(400).json({ success: false, message: 'originHubId is required' });
  if (!destinationCity || !destinationCity.trim()) return res.status(400).json({ success: false, message: 'destinationCity is required' });
  if (weightKg === undefined || weightKg === null) return res.status(400).json({ success: false, message: 'weightKg is required' });

  const weight = parseFloat(weightKg);
  if (isNaN(weight) || weight < 0.1 || weight > 30) {
    return res.status(400).json({ success: false, message: 'weightKg must be between 0.1 and 30' });
  }

  if (serviceType && !['standard', 'express'].includes(serviceType)) {
    return res.status(400).json({ success: false, message: 'serviceType must be standard or express' });
  }

  next();
}

module.exports = validateParcel;
