# VogSnap Mobile

React Native / Expo app for the VogSnap fashion discovery platform.

## Stack

| Technology | Role |
|---|---|
| Expo 53 | Build toolchain + EAS |
| React Native 0.79 | UI framework |
| expo-router | File-based routing |
| TypeScript | Type safety |
| Axios | HTTP client |
| expo-secure-store | JWT secure storage |
| expo-constants | Environment variable injection |
| Firebase JS SDK | Auth (Google, phone) |

## Directory Layout

```
apps/mobile/
├── api/
│   └── feedApi.ts         # Product feed + search API calls (no hardcoded URLs)
├── app/
│   ├── (tabs)/            # Bottom-tab screens (index, explore, brands, profile, search)
│   ├── screens/           # Full-screen views (product details, auth, cart, …)
│   └── _layout.tsx        # Root layout (AuthContext provider)
├── components/            # Reusable UI components
├── config/
│   ├── apiClient.ts       # Axios singleton: base URL, auth interceptor, error normaliser
│   └── env.ts             # API_URL and IMAGE_HOST from expo-constants (no IPs in code)
├── constants/             # Design tokens (colours)
├── contexts/
│   └── AuthContext.tsx    # JWT state, sign-in / sign-out
├── styles/                # StyleSheet files co-located with screens
├── app.config.js          # Dynamic Expo config — reads EXPO_PUBLIC_* env vars
└── package.json
```

## Running Locally

```bash
# From monorepo root
make run-mobile
# → npx expo start
```

Scan the QR code with [Expo Go](https://expo.dev/client) or press `i` / `a` to launch in a simulator.

## Environment Variables

Create `.env` at the monorepo root (see `.env.example`) and set:

```
EXPO_PUBLIC_API_URL=http://<your-machine-ip>:8000
EXPO_PUBLIC_IMAGE_HOST=http://<your-machine-ip>:8001
```

> Use your LAN IP (not `localhost`) when testing on a physical device.

These are read in `app.config.js` and injected into `Constants.expoConfig.extra` at build time. `apps/mobile/config/env.ts` exposes them as typed constants used throughout the app.

## Key Patterns

- **No hardcoded URLs or IPs** anywhere in component code. All network calls go through `apiClient.ts`.
- **Auth tokens** stored in `expo-secure-store`, never `AsyncStorage`.
- **Image URLs** are always built server-side and returned as full `http://…` paths, or resolved in `feedApi.ts` via `normaliseImageUrl()`.
