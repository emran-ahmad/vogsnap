import { AntDesign, Ionicons, MaterialIcons } from "@expo/vector-icons";
import { router } from "expo-router";
import React, { useRef, useState } from "react";
import {
  ActivityIndicator,
  Alert,
  ImageBackground,
  Pressable,
  Text,
  TextInput,
  TouchableOpacity,
  View,
} from "react-native";
import { useAuth } from "../../contexts/AuthContext";
import { styles } from "../../styles/SignInScreen.styles";

const SignInScreen = () => {
  const { signIn } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const passwordRef = useRef<TextInput>(null);

  const handleLogin = async () => {
    if (!email || !password) {
      return Alert.alert("Missing Info", "Please enter both email and password.");
    }
    setLoading(true);
    try {
      await signIn(email.trim(), password);
      router.replace('/');
    } catch (_) {
      // error already shown by AuthContext
    } finally {
      setLoading(false);
    }
  };

  return (
    <ImageBackground
      source={require("../../assets/images/login.jpg")}
      style={styles.container}
      resizeMode="cover"
    >
      <TouchableOpacity style={styles.closeButton} onPress={() => router.back()}>
        <Ionicons name="close" size={24} color="#fff" />
      </TouchableOpacity>
      <View style={styles.overlay}>
        <Text style={styles.title}>VogSnap</Text>
        <Text style={styles.subtitle}>Log in</Text>

        <View style={styles.inputContainer}>
          <MaterialIcons name="email" size={20} color="white" style={styles.icon} />
          <TextInput
            style={styles.input}
            placeholder="Email"
            placeholderTextColor="#aaa"
            keyboardType="email-address"
            autoCapitalize="none"
            returnKeyType="next"
            onSubmitEditing={() => passwordRef.current?.focus()}
            value={email}
            onChangeText={setEmail}
          />
        </View>

        <View style={styles.inputContainer}>
          <MaterialIcons name="lock" size={20} color="white" style={styles.icon} />
          <TextInput
            ref={passwordRef}
            style={styles.input}
            placeholder="Password"
            placeholderTextColor="#aaa"
            secureTextEntry={!showPassword}
            returnKeyType="done"
            value={password}
            onChangeText={setPassword}
          />
          <TouchableOpacity onPress={() => setShowPassword(!showPassword)}>
            <MaterialIcons
              name={showPassword ? "visibility" : "visibility-off"}
              size={20}
              color="#ccc"
            />
          </TouchableOpacity>
        </View>

        <Pressable
          style={styles.loginButton}
          onPress={handleLogin}
          disabled={loading}
        >
          {loading ? <ActivityIndicator color="#000" /> : <Text style={styles.buttonText}>Log in</Text>}
        </Pressable>

        <Pressable onPress={() => Alert.alert("Help", "Reset password instructions sent to email")}>
          <Text style={styles.linkText}>Trouble Logging In?</Text>
        </Pressable>

        <View style={styles.socialContainer}>
          <Pressable style={styles.socialButton} onPress={() => Alert.alert("Phone Login")}>
            <MaterialIcons name="phone" size={24} color="black" />
          </Pressable>
          <Pressable style={styles.socialButton} onPress={() => Alert.alert("Google Login")}>
            <AntDesign name="google" size={20} color="#DB4437" />
          </Pressable>
        </View>

        <Pressable onPress={() => router.replace("/screens/EmailSignUpScreen")}>
          <Text style={styles.linkText}>
            Don’t have an account? <Text style={styles.registerText}>Register</Text>
          </Text>
        </Pressable>
      </View>
    </ImageBackground>
  );
};

export default SignInScreen;
