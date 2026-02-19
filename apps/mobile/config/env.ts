/**
 * apps/mobile/config/env.ts
 * ~~~~~~~~~~~~~~~~~~~~~~~~~
 * Centralised environment configuration for the Expo mobile app.
 *
 * Values are read from Expo's extra config (app.config.js) which in turn reads
 * from the environment at build time.  This means you never hard-code IPs or
 * secrets inside component files.
 *
 * Usage:
 *   import { API_URL, IMAGE_HOST } from '@/config/env';
 *   const feed = await fetch(`${API_URL}/api/products`);
 */

import Constants from 'expo-constants';

const extra = (Constants.expoConfig?.extra ?? {}) as Record<string, string>;

/** Base URL of the Vogsnap FastAPI backend */
export const API_URL: string =
  extra.API_URL ?? process.env.EXPO_PUBLIC_API_URL ?? 'http://localhost:8000';

/** Base URL of the image file server */
export const IMAGE_HOST: string =
  extra.IMAGE_HOST ?? process.env.EXPO_PUBLIC_IMAGE_HOST ?? 'http://localhost:8001';
