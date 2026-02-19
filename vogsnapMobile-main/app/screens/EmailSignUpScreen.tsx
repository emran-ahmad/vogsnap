import { Ionicons, MaterialIcons } from "@expo/vector-icons";
import { router } from "expo-router";
import React, { useState } from "react";
import {
  ActivityIndicator,
  Alert,
  ImageBackground,
  Modal,
  Text,
  TextInput,
  TouchableOpacity,
  View,
} from "react-native";
import { styles } from "../../styles/EmailSignUpScreen.styles";

const SEND_CODE_URL = "http://172.16.144.191:8000/api/auth/send-code";
const VERIFY_CODE_URL = "http://172.16.144.191:8000/api/auth/verify-email";

const EmailSignUpScreen = () => {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [loading, setLoading] = useState(false);

  const [showModal, setShowModal] = useState(false);
  const [verificationCode, setVerificationCode] = useState("");

  const handleSendCode = async () => {
    // Build as form-data
    const form = new FormData();
    form.append("name", name);
    form.append("email", email);
    form.append("password", password);

    console.log("🔍 Sending form-data to send-code:", { name, email, password });

    setLoading(true);
    try {
      const resp = await fetch(SEND_CODE_URL, {
        method: "POST",
        // IMPORTANT: do NOT set Content-Type here; fetch will set the correct multipart boundary
        body: form,
      });

      const text = await resp.text();
      console.log(`📥 [${resp.status}] send-code response:`, text);

      let data: any;
      try {
        data = JSON.parse(text);
      } catch {
        throw new Error("Server returned non‑JSON response");
      }

      if (resp.ok) {
        setShowModal(true);
      } else {
        Alert.alert("Signup Failed", data.detail || JSON.stringify(data));
      }
    } catch (err: any) {
      console.error("🚨 handleSendCode error:", err);
      Alert.alert("Error", err.message || "Could not send code.");
    } finally {
      setLoading(false);
    }
  };

  const handleVerifyCodeAndSignup = async () => {
    setLoading(true);
    try {
      const resp = await fetch(VERIFY_CODE_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, code: verificationCode }),
      });

      const text = await resp.text();
      console.log(`📥 [${resp.status}] verify-email response:`, text);

      let data: any;
      try {
        data = JSON.parse(text);
      } catch {
        throw new Error("Server returned non‑JSON response");
      }

      if (!resp.ok) {
        Alert.alert("Invalid Code", data.detail || "Verification failed.");
        return;
      }

      Alert.alert("Success", "Account created and verified!", [
        { text: "OK", onPress: () => router.replace("/screens/signInScreen") },
      ]);
      resetFields();
      setShowModal(false);
    } catch (err: any) {
      console.error("🚨 handleVerifyCode error:", err);
      Alert.alert("Error", err.message || "Something went wrong.");
    } finally {
      setLoading(false);
    }
  };

  const resetFields = () => {
    setName("");
    setEmail("");
    setPassword("");
    setConfirmPassword("");
    setVerificationCode("");
  };

  const handleInitialSubmit = () => {
    if (!name || !email || !password || !confirmPassword) {
      Alert.alert("Missing Info", "Please fill all fields.");
      return;
    }
    if (password !== confirmPassword) {
      Alert.alert("Password Mismatch", "Passwords must match.");
      return;
    }
    handleSendCode();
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
        <Text style={styles.subtitle}>Create Account</Text>

        {/* Name */}
        <View style={styles.inputContainer}>
          <MaterialIcons name="person" size={20} color="white" style={styles.icon} />
          <TextInput
            style={styles.input}
            placeholder="Full Name"
            placeholderTextColor="#aaa"
            value={name}
            onChangeText={setName}
          />
        </View>

        {/* Email */}
        <View style={styles.inputContainer}>
          <MaterialIcons name="email" size={20} color="white" style={styles.icon} />
          <TextInput
            style={styles.input}
            placeholder="Email"
            placeholderTextColor="#aaa"
            keyboardType="email-address"
            autoCapitalize="none"
            value={email}
            onChangeText={setEmail}
          />
        </View>

        {/* Password */}
        <View style={styles.inputContainer}>
          <MaterialIcons name="lock" size={20} color="white" style={styles.icon} />
          <TextInput
            style={styles.input}
            placeholder="Password"
            placeholderTextColor="#aaa"
            secureTextEntry={!showPassword}
            value={password}
            onChangeText={setPassword}
          />
          <TouchableOpacity onPress={() => setShowPassword(!showPassword)}>
            <MaterialIcons
              name={showPassword ? "visibility" : "visibility-off"}
              size={20}
              color="#aaa"
            />
          </TouchableOpacity>
        </View>

        {/* Confirm Password */}
        <View style={styles.inputContainer}>
          <MaterialIcons name="lock-outline" size={20} color="white" style={styles.icon} />
          <TextInput
            style={styles.input}
            placeholder="Confirm Password"
            placeholderTextColor="#aaa"
            secureTextEntry={!showConfirmPassword}
            value={confirmPassword}
            onChangeText={setConfirmPassword}
          />
          <TouchableOpacity onPress={() => setShowConfirmPassword(!showConfirmPassword)}>
            <MaterialIcons
              name={showConfirmPassword ? "visibility" : "visibility-off"}
              size={20}
              color="#aaa"
            />
          </TouchableOpacity>
        </View>

        {/* Sign Up Button */}
        <TouchableOpacity
          style={styles.signupButton}
          onPress={handleInitialSubmit}
          disabled={loading}
        >
          {loading ? <ActivityIndicator color="#000" /> : <Text style={styles.buttonText}>Sign Up</Text>}
        </TouchableOpacity>

        <TouchableOpacity onPress={() => router.replace("/screens/signInScreen")}>
          <Text style={styles.linkText}>
            Already have an account? <Text style={styles.registerText}>Login</Text>
          </Text>
        </TouchableOpacity>
      </View>

      {/* Verification Modal */}
      <Modal visible={showModal} transparent animationType="slide">
        <View style={styles.modalContainer}>
          <View style={styles.modalContent}>
            <Text style={styles.modalTitle}>Verify Your Email</Text>
            <TextInput
              style={styles.modalInput}
              placeholder="Enter Verification Code"
              placeholderTextColor="#aaa"
              keyboardType="numeric"
              value={verificationCode}
              onChangeText={setVerificationCode}
            />
            <TouchableOpacity
              style={styles.modalButton}
              onPress={handleVerifyCodeAndSignup}
              disabled={loading}
            >
              {loading ? <ActivityIndicator color="#fff" /> : <Text style={styles.modalButtonText}>Verify & Finish Signup</Text>}
            </TouchableOpacity>
          </View>
        </View>
      </Modal>
    </ImageBackground>
  );
};

export default EmailSignUpScreen;
