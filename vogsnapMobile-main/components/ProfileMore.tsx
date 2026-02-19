// app/screens/SettingsScreen.tsx
import {
  Entypo,
  Feather,
  FontAwesome5,
  MaterialIcons,
} from "@expo/vector-icons";
import { router } from "expo-router";
import React from "react";
import {
  Alert,
  FlatList,
  ListRenderItemInfo,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
} from "react-native";
import { useAuth } from "../contexts/AuthContext";

type SettingItemData = {
  key: string;
  icon: React.ReactNode;
  label: string;
  onPress: () => void;
};

export default function SettingsScreen() {
  const { signOut, user } = useAuth();

  const handleTrackOrder = () => router.push("/screens/OrderHistory");
  const handleShippingAddress = () =>
    router.push("/screens/ShippingAddressScreen01");
  const handlePaymentDetails = () => router.push("/screens/Paymentdetails");
  const handleChangePassword = () =>
    router.push("/screens/ChangePasswordScreen");
  const handleLogout = () => {
    Alert.alert(
      "Log Out",
      "Do you want to log out?",
      [
        { text: "Cancel", style: "cancel" },
        {
          text: "Log Out",
          style: "destructive",
          onPress: async () => {
            try {
              await signOut();
              router.replace("/");
            } catch (err) {
              console.error(err);
              Alert.alert("Error", "Could not log out. Please try again.");
            }
          },
        },
      ],
      { cancelable: true }
    );
  };

  // if the user is logged in, we’ll pass their ID into the route
  const handleFollowingBrands = () => {
    if (user?._id) {
      router.push({
        pathname: "/screens/FollowingBrandsScreen",
        params: { customerId: user._id },
      });
    }
  };

  const settings: SettingItemData[] = [
    {
      key: "trackOrders",
      icon: <FontAwesome5 name="truck" size={20} color="white" />,
      label: "Track Orders",
      onPress: handleTrackOrder,
    },
    {
      key: "shippingAddress",
      icon: <FontAwesome5 name="building" size={20} color="white" />,
      label: "Shipping Address",
      onPress: handleShippingAddress,
    },
    {
      key: "paymentDetails",
      icon: <MaterialIcons name="payment" size={20} color="white" />,
      label: "Payment Details",
      onPress: handlePaymentDetails,
    },
    {
      key: "changePassword",
      icon: <Entypo name="key" size={20} color="white" />,
      label: "Change Password",
      onPress: handleChangePassword,
    },
    {
      key: "followingBrands",
      icon: <MaterialIcons name="local-offer" size={28} color="white" />,
      label: "Following Brands",
      onPress: handleFollowingBrands,
    },
    {
      key: "logout",
      icon: <Feather name="log-out" size={20} color="white" />,
      label: "Log Out",
      onPress: handleLogout,
    },
    
  ];

  const renderItem = ({ item }: ListRenderItemInfo<SettingItemData>) => (
    <TouchableOpacity style={styles.item} onPress={item.onPress}>
      <View style={styles.iconContainer}>{item.icon}</View>
      <Text style={styles.label}>{item.label}</Text>
      <Entypo
        name="chevron-right"
        size={20}
        color="white"
        style={styles.arrow}
      />
    </TouchableOpacity>
  );

  return (
    <FlatList
      data={settings}
      renderItem={renderItem}
      keyExtractor={(item) => item.key}
      contentContainerStyle={styles.container}
    />
  );
}

const styles = StyleSheet.create({
  container: {
    padding: 16,
    backgroundColor: "#111",
  },
  item: {
    flexDirection: "row",
    alignItems: "center",
    backgroundColor: "#1E1E1E",
    borderRadius: 12,
    paddingVertical: 18,
    paddingHorizontal: 16,
    marginVertical: 8,
  },
  iconContainer: {
    width: 30,
    alignItems: "center",
  },
  label: {
    flex: 1,
    marginLeft: 12,
    fontSize: 16,
    color: "white",
  },
  arrow: {
    marginLeft: 10,
  },
});
