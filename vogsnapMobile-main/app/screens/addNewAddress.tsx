// File: app/screens/addNewAddress.tsx

import { Ionicons } from "@expo/vector-icons";
import { Picker } from "@react-native-picker/picker";
import axios from "axios";
import { router, useLocalSearchParams } from "expo-router";
import React, { useEffect, useState } from "react";
import {
    Alert,
    InputAccessoryView,
    Keyboard,
    KeyboardAvoidingView,
    Platform,
    ScrollView,
    Text,
    TextInput,
    TouchableOpacity,
    View,
} from "react-native";
import { useAuth } from "../../contexts/AuthContext"; // adjust path if needed
import { styles } from "../../styles/ShippingAddress.styles";

const pakistaniCities = [
  "Karachi",
  "Lahore",
  "Islamabad",
  "Rawalpindi",
  "Faisalabad",
  "Multan",
  "Peshawar",
  "Quetta",
  "Sialkot",
  "Hyderabad",
];

const AddNewAddress: React.FC = () => {
  const { user, token } = useAuth();
  const params = useLocalSearchParams();

  // If params.id exists, we're editing; otherwise, creating new
  const isEditing = Boolean(params.id);

  const [email, setEmail] = useState("");
  const [phoneNumber, setPhoneNumber] = useState("");
  const [fullName, setFullName] = useState("");
  const [address, setAddress] = useState("");
  const [city, setCity] = useState("");
  const [zipCode, setZipCode] = useState("");
  const [isSaving, setIsSaving] = useState(false);

  const inputAccessoryViewID = "done-bar";

  // Pre-fill fields if editing, using params
  useEffect(() => {
    if (isEditing) {
      setFullName(params.full_name as string || "");
      setEmail(params.email as string || "");
      setPhoneNumber(params.phone_number as string || "");
      setAddress(params.address as string || "");
      setCity(params.city as string || "");
      setZipCode(params.zip_code as string || "");
    }
  }, [params]);

  const handleSaveAddress = async () => {
    if (!user || !token) {
      Alert.alert("Error", "You must be signed in to save an address.");
      return;
    }

    if (
      !email.trim() ||
      !phoneNumber.trim() ||
      !fullName.trim() ||
      !address.trim() ||
      !city.trim() ||
      !zipCode.trim()
    ) {
      Alert.alert("Validation Error", "Please fill in all fields.");
      return;
    }

    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(email)) {
      Alert.alert("Invalid Email", "Please enter a valid email address.");
      return;
    }

    const phoneRegex = /^((\+92)|(0092))-{0,1}\d{3}-{0,1}\d{7}$|^\d{11}$/;
    if (!phoneRegex.test(phoneNumber)) {
      Alert.alert("Invalid Phone", "Enter a valid Pakistani phone number.");
      return;
    }

    const payload = {
      uid: user._id,
      shipping_address: {
        email,
        phone_number: phoneNumber,
        full_name: fullName,
        address,
        city,
        zip_code: zipCode,
      },
    };

    try {
      setIsSaving(true);

      // Check existing to decide message
      let alreadyHasAddress = false;
      try {
        const getRes = await axios.get(
          `http://172.16.144.191:8000/api/customers/${user._id}`,
          {
            headers: {
              Authorization: `Bearer ${token}`,
            },
          }
        );
        alreadyHasAddress = Boolean(getRes.data?.shipping_address);
      } catch {
        // If GET fails, treat as no existing address
      }

      await axios.post(
        "http://172.16.144.191:8000/api/customers/save-customer-address",
        payload,
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      Alert.alert(
        "Success",
        alreadyHasAddress
          ? "Address updated successfully!"
          : "Address saved successfully!"
      );
      router.back();
    } catch (error: any) {
      console.error("🔴 Save/Update error:", error.response?.data || error.message);
      Alert.alert(
        "Error",
        error.response?.data?.detail || "Failed to save address. Please try again."
      );
    } finally {
      setIsSaving(false);
    }
  };

  const handleCloseKeyboard = () => {
    Keyboard.dismiss();
  };

  return (
    <>
      <KeyboardAvoidingView
        behavior={Platform.OS === "ios" ? "padding" : undefined}
        style={{ flex: 1 }}
      >
        <ScrollView
          showsVerticalScrollIndicator={false}
          contentContainerStyle={styles.container}
          keyboardShouldPersistTaps="handled"
        >
          {/* BACK BUTTON */}
          <TouchableOpacity
            style={styles.closeButton}
            onPress={() => router.back()}
          >
            <Ionicons name="arrow-back" size={24} color="#fff" />
          </TouchableOpacity>

          <Text style={styles.title}>
            {isEditing ? "Edit Shipping Address" : "New Shipping Address"}
          </Text>

          {/* CONTACT DETAILS */}
          <Text style={styles.section}>Contact Details</Text>
          <TextInput
            style={styles.input}
            placeholder="Email"
            placeholderTextColor="#ccc"
            value={email}
            onChangeText={setEmail}
            keyboardType="email-address"
            autoCapitalize="none"
            returnKeyType="done"
          />
          <TextInput
            style={styles.input}
            placeholder="Phone Number"
            placeholderTextColor="#ccc"
            value={phoneNumber}
            onChangeText={setPhoneNumber}
            keyboardType="number-pad"
            returnKeyType="done"
            inputAccessoryViewID={
              Platform.OS === "ios" ? inputAccessoryViewID : undefined
            }
          />

          {/* SHIPPING DETAILS */}
          <Text style={styles.section}>Shipping Details</Text>
          <TextInput
            style={styles.input}
            placeholder="Full Name"
            placeholderTextColor="#ccc"
            value={fullName}
            onChangeText={setFullName}
            returnKeyType="done"
          />
          <TextInput
            style={styles.input}
            placeholder="Address"
            placeholderTextColor="#ccc"
            value={address}
            onChangeText={setAddress}
            returnKeyType="done"
          />
          <TextInput
            style={styles.input}
            placeholder="Zip Code"
            placeholderTextColor="#ccc"
            value={zipCode}
            onChangeText={setZipCode}
            keyboardType="number-pad"
            returnKeyType="done"
            inputAccessoryViewID={
              Platform.OS === "ios" ? inputAccessoryViewID : undefined
            }
          />

          {/* CITY PICKER */}
          <View style={styles.pickerContainer}>
            <Picker
              selectedValue={city}
              onValueChange={(itemValue) => setCity(itemValue)}
              style={styles.picker}
            >
              <Picker.Item label="Select City" value="" />
              {pakistaniCities.map((cityName) => (
                <Picker.Item key={cityName} label={cityName} value={cityName} />
              ))}
            </Picker>
            <Ionicons
              name="chevron-down"
              size={20}
              color="#ccc"
              style={styles.pickerIcon}
            />
          </View>

          {/* SAVE/UPDATE BUTTON */}
          <TouchableOpacity
            style={[styles.button, isSaving && { opacity: 0.5 }]}
            onPress={handleSaveAddress}
            disabled={isSaving}
          >
            <Text style={styles.buttonText}>
              {isSaving
                ? "Saving..."
                : isEditing
                ? "Update Address"
                : "Save Address"}
            </Text>
          </TouchableOpacity>
        </ScrollView>
      </KeyboardAvoidingView>

      {/* iOS “Done” BAR ABOVE KEYBOARD */}
      {Platform.OS === "ios" && (
        <InputAccessoryView nativeID={inputAccessoryViewID}>
          <View
            style={{
              backgroundColor: "#222",
              padding: 10,
              alignItems: "flex-end",
              borderTopColor: "#444",
              borderTopWidth: 1,
            }}
          >
            <TouchableOpacity onPress={handleCloseKeyboard}>
              <Text style={{ color: "#00bcd4", fontWeight: "bold" }}>
                Done
              </Text>
            </TouchableOpacity>
          </View>
        </InputAccessoryView>
      )}
    </>
  );
};

export default AddNewAddress;
