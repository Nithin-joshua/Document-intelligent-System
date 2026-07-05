// Basic Next.js configuration for the frontend app.

/** @type {import('next').NextConfig} */
const nextConfig = {
  webpack: (config, { dev }) => {
    // Disable Webpack filesystem caching in development mode.
    // This prevents "EIO: i/o error, write/scandir" exceptions caused by Docker
    // file synchronization lag on Windows hosts.
    if (dev) {
      config.cache = false;
    }
    return config;
  },
}

module.exports = nextConfig
