const NodeCache = require('node-cache');

const cache = new NodeCache({ stdTTL: 60, checkperiod: 120 });

const HUB_CACHE_KEY = 'hubs:all';

module.exports = { cache, HUB_CACHE_KEY };
