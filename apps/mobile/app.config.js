/**
 * apps/mobile/app.config.js
 * ~~~~~~~~~~~~~~~~~~~~~~~~~
 * Dynamic Expo configuration.
 *
 * Set the following environment variables before running `expo start` or
 * `eas build` to point the app at the correct backend:
 *
 *   EXPO_PUBLIC_API_URL      – FastAPI base URL  (default: http://localhost:8000)
 *   EXPO_PUBLIC_IMAGE_HOST   – Static image host (default: http://localhost:8001)
 *
 * The values are injected into the JS bundle via `Constants.expoConfig.extra`
 * so they work on real devices, emulators, and EAS builds alike.
 */

module.exports = ({ config }) => ({
  ...config,
  extra: {
    API_URL: process.env.EXPO_PUBLIC_API_URL ?? 'http://localhost:8000',
    IMAGE_HOST: process.env.EXPO_PUBLIC_IMAGE_HOST ?? 'http://localhost:8001',
    // Keep any extra keys already set in app.json intact
    ...(config.extra ?? {}),
    // Override the two we own (our values take precedence)
    API_URL: process.env.EXPO_PUBLIC_API_URL ?? 'http://localhost:8000',
    IMAGE_HOST: process.env.EXPO_PUBLIC_IMAGE_HOST ?? 'http://localhost:8001',
  },
});
