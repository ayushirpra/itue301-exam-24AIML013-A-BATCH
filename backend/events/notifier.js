const { EventEmitter } = require('events');

class ParcelNotifier extends EventEmitter {}

const notifier = new ParcelNotifier();

// Listener: simulate SMS with 2-second delay
notifier.on('parcel-booked', (data) => {
  console.log(`[NOTIFY] start ${new Date().toISOString()} — Sending SMS for ${data.trackingId} to ${data.email}`);
  setTimeout(() => {
    try {
      console.log(`[NOTIFY] done  ${new Date().toISOString()} — SMS sent: Parcel ${data.trackingId} to ${data.destinationCity} booked.`);
    } catch (err) {
      console.error('[NOTIFY] error', err.message);
    }
  }, 2000);
});

notifier.on('error', (err) => {
  console.error('[NOTIFY] EventEmitter error:', err.message);
});

module.exports = notifier;
