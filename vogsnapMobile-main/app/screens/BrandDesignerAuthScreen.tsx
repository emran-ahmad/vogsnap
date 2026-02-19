import { Ionicons } from "@expo/vector-icons";
import * as ImagePicker from "expo-image-picker";
import { useLocalSearchParams, useRouter } from "expo-router";
import React, { useState } from "react";
import {
    ActivityIndicator,
    Alert,
    Image,
    ImageBackground,
    ScrollView,
    Text,
    TextInput,
    TouchableOpacity,
    View,
} from "react-native";
import { local } from "../../styles/BrandDesignerAuthScreen.local";
import { styles as global } from "../../styles/EmailSignUpScreen.styles";

export default function BrandDesignerAuthScreen() {
  const router = useRouter();
  const { role } = useLocalSearchParams<{ role: "brand" | "designer" }>();
  const isBrand = role === "brand";
  const isDesigner = role === "designer";

  const [logo, setLogo] = useState<string | null>(null);
  const [name, setName] = useState("");
  const [website, setWebsite] = useState("");
  const [email, setEmail] = useState("");
  const [contact, setContact] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);

  const pickImage = async () => {
    const res = await ImagePicker.launchImageLibraryAsync({
      mediaTypes: "images",
      allowsEditing: true,
      aspect: [1, 1],
      quality: 0.7,
    });
    if (!res.canceled && res.assets.length > 0) {
      setLogo(res.assets[0].uri);
    }
  };

  const validate = () => {
    if (!logo && isBrand) {
      Alert.alert("Validation Error", "Brand logo is required.");
      return false;
    }
    if (!name.trim()) {
      Alert.alert("Validation Error", "Name is required.");
      return false;
    }
    if (isBrand && !website.trim()) {
      Alert.alert("Validation Error", "Website URL is required for brands.");
      return false;
    }
    if (!email.trim()) {
      Alert.alert("Validation Error", "Email is required.");
      return false;
    }
    if (!contact.trim()) {
      Alert.alert("Validation Error", "Contact is required.");
      return false;
    }
    if (isDesigner) {
      if (!password) {
        Alert.alert("Validation Error", "Password is required for designers.");
        return false;
      }
      if (password !== confirmPassword) {
        Alert.alert("Validation Error", "Passwords do not match.");
        return false;
      }
    }
    return true;
  };

  const handleSignUp = async () => {
    if (!validate()) return;
    setLoading(true);
    try {
      const form = new FormData();
      form.append("name", name);
      form.append("email", email);
      form.append("contact", contact);
      if (isBrand) {
        form.append("website", website);
        form.append("logo", {
          uri: logo!,
          name: "logo.jpg",
          type: "image/jpeg",
        } as any);
      }
      if (isDesigner) {
        form.append("password", password);
        if (logo) {
          form.append("profile_image", {
            uri: logo,
            name: "profile.jpg",
            type: "image/jpeg",
          } as any);
        }
      }
      const endpoint = isBrand ? 
        "http://172.16.144.191:8000/api/brands/register" :
        "http://172.16.144.191:8000/api/designers/register";
      const res = await fetch(endpoint, {
        method: "POST",
        headers: {
          "Content-Type": "multipart/form-data",
        },
        body: form,
      });
      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.detail || "Registration failed");
      }
      Alert.alert("Success", data.msg || "Registered successfully", [
        { text: "OK", onPress: () => router.replace("/screens/signInScreen") }
      ]);
    } catch (err: any) {
      Alert.alert("Error", err.message || "An error occurred");
    } finally {
      setLoading(false);
    }
  };

  return (
    <View style={local.container}>
      <ImageBackground
        source={require("../../assets/images/login.jpg")}
        style={local.background}
        resizeMode="cover"
      />

      <ScrollView
        contentContainerStyle={local.form}
        showsVerticalScrollIndicator={false}
        keyboardShouldPersistTaps="handled"
      >
        <Text style={global.title}>
          {isBrand ? "Join as a Brand" : "Join as a Designer"}
        </Text>
        <Text style={global.subtitle}>Create your account</Text>

        <TouchableOpacity onPress={pickImage} style={local.logoContainer}>
          {logo ? (
            <Image source={{ uri: logo }} style={local.logoImage} />
          ) : (
            <View style={local.logoPlaceholder}>
              <Ionicons name="camera" size={32} color="#888" />
              <Text style={local.logoText}>
                {isBrand ? " Brand Logo " : "Upload "}
              </Text>
            </View>
          )}
        </TouchableOpacity>

        {/* Name */}
        <View style={global.inputContainer}>
          <Ionicons name="person-outline" size={20} color="white" style={global.icon} />
          <TextInput
            placeholder={isBrand ? "Brand Name *" : "Designer Name *"}
            placeholderTextColor="#ccc"
            style={global.input}
            value={name}
            onChangeText={setName}
          />
        </View>

        {/* Website */}
        {isBrand && (
          <View style={global.inputContainer}>
            <Ionicons name="globe-outline" size={20} color="white" style={global.icon} />
            <TextInput
              placeholder="Website URL *"
              placeholderTextColor="#ccc"
              style={global.input}
              value={website}
              onChangeText={setWebsite}
              autoCapitalize="none"
            />
          </View>
        )}

        {/* Email */}
        <View style={global.inputContainer}>
          <Ionicons name="mail-outline" size={20} color="white" style={global.icon} />
          <TextInput
            placeholder="Email *"
            placeholderTextColor="#ccc"
            style={global.input}
            keyboardType="email-address"
            autoCapitalize="none"
            value={email}
            onChangeText={setEmail}
          />
        </View>

        {/* Contact */}
        <View style={global.inputContainer}>
          <Ionicons name="call-outline" size={20} color="white" style={global.icon} />
          <TextInput
            placeholder="Contact (email or phone) *"
            placeholderTextColor="#ccc"
            style={global.input}
            value={contact}
            onChangeText={setContact}
          />
        </View>

        {/* Passwords for Designer */}
        {isDesigner && (
          <>
            <View style={global.inputContainer}>
              <Ionicons name="lock-closed-outline" size={20} color="white" style={global.icon} />
              <TextInput
                placeholder="Password *"
                placeholderTextColor="#ccc"
                style={global.input}
                secureTextEntry={!showPassword}
                value={password}
                onChangeText={setPassword}
              />
              <TouchableOpacity onPress={() => setShowPassword(!showPassword)}>
                <Ionicons name={showPassword ? "eye-off-outline" : "eye-outline"} size={20} color="white" />
              </TouchableOpacity>
            </View>
            <View style={global.inputContainer}>
              <Ionicons name="lock-closed-outline" size={20} color="white" style={global.icon} />
              <TextInput
                placeholder="Confirm Password *"
                placeholderTextColor="#ccc"
                style={global.input}
                secureTextEntry={!showPassword}
                value={confirmPassword}
                onChangeText={setConfirmPassword}
              />
              <TouchableOpacity onPress={() => setShowPassword(!showPassword)}>
                <Ionicons name={showPassword ? "eye-off-outline" : "eye-outline"} size={20} color="white" />
              </TouchableOpacity>
            </View>
          </>
        )}

        {/* Sign Up Button */}
        <TouchableOpacity style={global.signupButton} onPress={handleSignUp} disabled={loading}>
          {loading ? <ActivityIndicator color="#fff" /> : <Text style={global.buttonText}>Sign Up</Text>}
        </TouchableOpacity>

        <Text style={global.linkText}>
          Already have an account?{' '}
          <Text style={global.registerText} onPress={() => router.replace("/screens/signInScreen")}>Sign In</Text>
        </Text>
      </ScrollView>
    </View>
  );
}