import * as SecureStore from "expo-secure-store";
import React, { createContext, useContext, useEffect, useState } from "react";
import { Alert } from "react-native";

export type UserType = {
  _id: string;
  name: string;
  email: string;
  is_verified: boolean;
  photoURL?: string;
};

type AuthContextType = {
  user: UserType | null;
  token: string | null;
  loading: boolean;
  signIn: (email: string, password: string) => Promise<void>;
  signOut: () => Promise<void>;
  updateProfileName: (name: string) => Promise<void>;
  updateProfilePhoto: (photoUri: string) => Promise<void>;
};

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider = ({ children }: { children: React.ReactNode }) => {
  const [user, setUser] = useState<UserType | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadTokenAndProfile = async () => {
      const savedToken = await SecureStore.getItemAsync("authToken");
      if (savedToken) {
        setToken(savedToken);
        try {
          const res = await fetch("http://172.16.144.191:8000/api/auth/me", {
            headers: { Authorization: `Bearer ${savedToken}` },
          });
          if (res.ok) {
            const data: UserType = await res.json();
            setUser(data);
          } else {
            await SecureStore.deleteItemAsync("authToken");
            setToken(null);
            setUser(null);
          }
        } catch {
          setToken(null);
          setUser(null);
        }
      }
      setLoading(false);
    };
    loadTokenAndProfile();
  }, []);

  const signIn = async (email: string, password: string) => {
    try {
      const res = await fetch("http://172.16.144.191:8000/api/auth/signin", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password }),
      });
      const data = await res.json();
      if (!res.ok) {
        throw new Error(
          res.status === 403
            ? "Email not verified. Please verify first."
            : data.detail || "Invalid credentials."
        );
      }
      if (!data.token || !data.user) {
        throw new Error("Invalid response from server.");
      }
      await SecureStore.setItemAsync("authToken", data.token);
      setToken(data.token);
      setUser(data.user as UserType);
    } catch (err: any) {
      Alert.alert("Login Failed", err.message || "An error occurred");
      throw err;
    }
  };

  const signOut = async () => {
    await SecureStore.deleteItemAsync("authToken");
    setToken(null);
    setUser(null);
  };

  const updateProfileName = async (name: string) => {
    if (!token) return;
    try {
      const res = await fetch("http://172.16.144.191:8000/api/auth/update-name", {
        method: "PUT",
        headers: {
          Authorization: `Bearer ${token}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ name }),
      });
      if (!res.ok) throw new Error("Unable to update name");
      const updated: UserType = await res.json();
      setUser(updated);
    } catch {
      Alert.alert("Update Failed", "Could not update name");
    }
  };

  const updateProfilePhoto = async (photoUri: string) => {
    if (!token) return;
    const form = new FormData();
    const ext = photoUri.split(".").pop();
    form.append("photo", {
      uri: photoUri,
      name: `profile.${ext}`,
      type: `image/${ext}`,
    } as any);

    try {
      const res = await fetch("http://172.16.144.191:8000/api/auth/update-photo", {
        method: "PUT",
        headers: { Authorization: `Bearer ${token}` },
        body: form,
      });
      if (!res.ok) throw new Error("Unable to update photo");
      const updated: UserType = await res.json();
      setUser(updated);
    } catch {
      Alert.alert("Update Failed", "Could not update photo");
    }
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        loading,
        signIn,
        signOut,
        updateProfileName,
        updateProfilePhoto,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = (): AuthContextType => {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
};
