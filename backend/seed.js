require('dotenv').config();
const mongoose = require('mongoose');
const Hub = require('./models/Hub');

const hubs = [
  { name: 'Ahmedabad Central Hub', city: 'Ahmedabad', pincode: '380001', isOperational: true },
  { name: 'Surat Logistics Hub',   city: 'Surat',     pincode: '395003', isOperational: true },
  { name: 'Vadodara Hub',          city: 'Vadodara',  pincode: '390001', isOperational: true },
  { name: 'Rajkot Hub (Offline)',  city: 'Rajkot',    pincode: '360001', isOperational: false }
];

mongoose
  .connect(process.env.MONGO_URI || 'mongodb://localhost:27017/swiftparcel')
  .then(async () => {
    await Hub.deleteMany({});
    const inserted = await Hub.insertMany(hubs);
    console.log('Seeded hubs:');
    inserted.forEach((h) => console.log(`  ${h.name} [${h.isOperational ? 'operational' : 'INACTIVE'}]`));
    mongoose.disconnect();
  })
  .catch((err) => {
    console.error('Seed failed:', err.message);
    process.exit(1);
  });
