'use strict';
// Offline comparison for Glasshouse #2521. Run in a fresh process with a checkout path.
// The fake HTTPS endpoint stands for a site already accepted by the default roots.
// This test inspects the first request options. It never opens a socket or validates a real certificate.
var fs = require('fs');
var https = require('https');
var http = require('http');
var path = require('path');
var assert = require('assert');
var EventEmitter = require('events').EventEmitter;
if (!process.argv[2]) throw new Error('Pass the path to a local Glasshouse checkout');
var root = path.resolve(process.argv[2]);
var file = path.join(root, 'server', 'mqtt-ca.pem');
var toBuffer = require(path.join(root, 'server/lib/util')).toBuffer;
var read = fs.readFileSync;
var calls = 0;
fs.readFileSync = function (p) {
  if (path.resolve(String(p)) === file) return toBuffer('MQTT-ONLY TEST PLACEHOLDER');
  return read.apply(fs, arguments);
};
http.request = function () { throw new Error('Only mocked HTTPS is expected'); };
https.request = function (opts, respond) {
  calls++;
  assert.strictEqual(opts.hostname, 'public.example');
  assert.strictEqual(opts.path, '/api/');
  assert.strictEqual(opts.rejectUnauthorized, true, 'verification must remain enabled');
  assert.strictEqual(opts.ca, undefined, 'the first connection to a public Home Assistant must use the built-in roots even with a private MQTT CA file');
  var req = new EventEmitter();
  req.setTimeout = function () { return req; };
  req.write = req.abort = function () {};
  req.end = function () {
    process.nextTick(function () {
      var reply = new EventEmitter();
      reply.headers = { 'content-type': 'application/json' };
      reply.statusCode = 200;
      reply.resume = function () { return reply; };
      respond(reply);
      reply.emit('data', toBuffer(JSON.stringify({ message: 'API running.' })));
      reply.emit('end');
    });
  };
  return req;
};
var ha = require(path.join(root, 'server/lib/haentity'));
var guard = setTimeout(function () { throw new Error('No response from the mocked endpoint'); }, 3000);
ha.init({ config: { homeAssistant: { url: 'https://public.example', token: 'fixture', updateMode: 'polling' } } });
ha.test({}, function (r) {
  clearTimeout(guard);
  assert.ok(r.ok, 'a public Home Assistant remains reachable');
  assert.strictEqual(calls, 1, 'no retry needed for a working public site');
  ha.init({ config: {} });
  console.log('PASS one HTTPS request, default trust, verification on, MQTT file present');
});
