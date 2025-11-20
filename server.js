const express = require('express');
const cors = require('cors');
const { createProxyMiddleware } = require('http-proxy-middleware');
const path = require('path');
const os = require('os');

const app = express();
const port = 3000;

// Get local IP address
const getLocalIP = () => {
    const interfaces = os.networkInterfaces();
    for (const name of Object.keys(interfaces)) {
        for (const iface of interfaces[name]) {
            // Skip over non-IPv4 and internal (loopback) addresses
            if (iface.family === 'IPv4' && !iface.internal) {
                return iface.address;
            }
        }
    }
    return 'localhost';
};

const localIP = getLocalIP();

// Configure CORS - allow both localhost and local IP
app.use(cors({
    origin: [`http://localhost:${port}`, `http://${localIP}:${port}`],
    methods: ['GET', 'POST'],
    allowedHeaders: ['Content-Type']
}));

// Serve static files
app.use(express.static(path.join(__dirname)));

// Proxy middleware for Ollama API
app.use('/api/generate', createProxyMiddleware({
    target: 'http://localhost:11434',
    changeOrigin: true,
    onProxyReq: (proxyReq, req, res) => {
        // Log the outgoing request
        console.log(`Proxying request to: ${proxyReq.path}`);
    },
    onProxyRes: (proxyRes, req, res) => {
        // Log the response
        console.log(`Received response from Ollama: ${proxyRes.statusCode}`);
    },
    onError: (err, req, res) => {
        console.error('Proxy Error:', err);
        res.status(500).json({ error: 'Proxy error occurred' });
    }
}));

// Serve index.html for all routes (SPA support)
app.get('*', (req, res) => {
    res.sendFile(path.join(__dirname, 'index.html'));
});

app.listen(port, '0.0.0.0', () => {
    console.log('=== MindMorph Development Server ===');
    console.log(`Local: http://localhost:${port}`);
    console.log(`Network: http://${localIP}:${port}`);
    console.log(`Ollama Proxy: http://localhost:11434`);
    console.log('===============================');
});
