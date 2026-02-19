import { useFocusEffect } from "@react-navigation/native";
import { useRouter } from "expo-router";
import React, { useEffect, useState } from "react";
import {
  ActivityIndicator,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
} from "react-native";
import { useAuth } from "../../contexts/AuthContext";
import { styles as profileStyles } from "../../styles/Profile.styles";
import LoggedInProfile from "../screens/LoggedInProfile";

type Role = "customer" | "designer" | "brand";

export default function Profile() {
  const { user, loading } = useAuth();
  const router = useRouter();
  const [selectedRole, setSelectedRole] = useState<Role | null>(null);

  // ✅ Reset role when screen regains focus (coming back from signIn)
  useFocusEffect(
    React.useCallback(() => {
      setSelectedRole(null);
    }, [])
  );

  // ✅ Navigate to appropriate screen based on role
  useEffect(() => {
    if (!selectedRole) return;

    if (selectedRole === "customer") {
      router.push("/screens/signInScreen");
    } else if (selectedRole === "designer" || selectedRole === "brand") {
      router.push({
        pathname: "/screens/BrandDesignerAuthScreen",
        params: { role: selectedRole },
      });
    
    }
  }, [selectedRole]);

  if (loading) {
    return (
      <View style={profileStyles.loaderContainer}>
        <ActivityIndicator size="large" color="#0000ff" />
      </View>
    );
  }

  if (user) {
    return <LoggedInProfile />;
  }

  // Step 1: Role selection
  return (
    <View style={localStyles.container}>
      <Text style={localStyles.title}>Join Vogsnap As</Text>
      {(["customer", "designer", "brand"] as Role[]).map((role) => (
        <TouchableOpacity
          key={role}
          style={localStyles.roleButton}
          onPress={() => setSelectedRole(role)}
        >
          <Text style={localStyles.roleText}>
            {role.charAt(0).toUpperCase() + role.slice(1)}
          </Text>
        </TouchableOpacity>
      ))}
    </View>
  );
}

const localStyles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: "#121212",
    justifyContent: "center",
    alignItems: "center",
    paddingHorizontal: 24,
  },
  title: {
    fontSize: 24,
    color: "white",
    marginBottom: 32,
    fontWeight: "bold",
    textAlign: "center",
  },
  roleButton: {
    backgroundColor: "#1e1e1e",
    paddingVertical: 14,
    paddingHorizontal: 24,
    borderRadius: 8,
    marginBottom: 16,
    width: "80%",
  },
  roleText: {
    color: "white",
    fontSize: 18,
    textAlign: "center",
  },
});
