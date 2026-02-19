// File: app/screens/ShippingAddressScreen.tsx

import { Feather, Ionicons } from "@expo/vector-icons";
import axios from "axios";
import { router } from "expo-router";
import React, { useEffect, useRef, useState } from "react";
import {
    Animated,
    ScrollView,
    Text,
    TouchableOpacity,
    View,
} from "react-native";
import { useAuth } from "../../contexts/AuthContext"; // adjust import path if needed
import { styles } from "../../styles/ShippingAddressScreen.styles";

// Define the shape of the address
interface Address {
  id: number;
  full_name: string;
  phone_number: string;
  address: string;
  city: string;
  zip_code: string;
  email: string;
}

const ShippingAddressScreen = () => {
  const { user, token } = useAuth();
  const [addresses, setAddresses] = useState<Address[]>([]);
  const [selectedAddressId, setSelectedAddressId] = useState<number>(1);
  const addressScale = useRef(new Animated.Value(1)).current;

  const bounce = (scaleRef: Animated.Value) => {
    Animated.sequence([
      Animated.timing(scaleRef, {
        toValue: 1.2,
        duration: 100,
        useNativeDriver: true,
      }),
      Animated.spring(scaleRef, {
        toValue: 1,
        friction: 3,
        useNativeDriver: true,
      }),
    ]).start();
  };

  const handleSelectAddress = (id: number) => {
    setSelectedAddressId(id);
    bounce(addressScale);
  };

  const handleEditAddress = (item: Address) => {
    router.push({
      pathname: "/screens/addNewAddress",
      params: {
        id: item.id.toString(),
        full_name: item.full_name,
        phone_number: item.phone_number,
        address: item.address,
        city: item.city,
        zip_code: item.zip_code,
        email: item.email,
      },
    });
  };

  const handleAddnewAddressbtn = () => {
    router.push("/screens/addNewAddress");
  };

  useEffect(() => {
    const fetchAddress = async () => {
      if (!user || !token) return;
      try {
        const res = await axios.get(
          `http://172.16.144.191:8000/api/customers/${user._id}`,
          {
            headers: {
              Authorization: `Bearer ${token}`,
            },
          }
        );
        const sa = res.data.shipping_address;
        if (sa) {
          const addr: Address = {
            id: 1,
            full_name: sa.full_name,
            phone_number: sa.phone_number,
            address: sa.address,
            city: sa.city,
            zip_code: sa.zip_code,
            email: sa.email,
          };
          setAddresses([addr]);
          setSelectedAddressId(1);
        }
      } catch {
        // Ignore errors (e.g. no address saved yet)
      }
    };
    fetchAddress();
  }, [user, token]);

  return (
    <View style={styles.container}>
      <TouchableOpacity style={styles.backButton} onPress={() => router.back()}>
        <Ionicons name="arrow-back" size={24} color="white" />
      </TouchableOpacity>

      <ScrollView showsVerticalScrollIndicator={false}>
        <Text style={styles.heading}>Shipping Address</Text>

        {addresses.map((item) => (
          <View key={item.id} style={styles.card}>
            <View style={styles.row}>
              <View>
                <Text style={styles.name}>{item.email}</Text>
                <Text style={styles.phone}>{item.phone_number}</Text>
                <Text style={styles.address}>{item.address}</Text>
                <Text style={styles.city}>{item.city}</Text>
                <Text style={styles.zipCode}>{item.zip_code}</Text>
              </View>
              <TouchableOpacity onPress={() => handleSelectAddress(item.id)}>
                <Animated.View
                  style={[
                    styles.radio,
                    selectedAddressId === item.id && styles.selectedRadio,
                    {
                      transform: [{ scale: addressScale }],
                    },
                  ]}
                />
              </TouchableOpacity>
            </View>

            <View style={styles.actionRow}>
              <TouchableOpacity onPress={() => handleEditAddress(item)}>
                {/* <Feather name="edit" size={20} color="red" /> */}
              </TouchableOpacity>
            </View>
          </View>
        ))}

        <TouchableOpacity
          style={styles.addBtn}
          onPress={handleAddnewAddressbtn}
        >
          <Text style={styles.addText}>＋ Add new Address</Text>
        </TouchableOpacity>
        <TouchableOpacity
          style={styles.addBtn}
          onPress={() => router.replace('/screens/Paymentdetails')}
        >
          <Text style={styles.addText}>
            Next  <Feather name="arrow-right" size={20} color="white" />
          </Text>
        </TouchableOpacity>
      </ScrollView>
    </View>
  );
};

export default ShippingAddressScreen;
