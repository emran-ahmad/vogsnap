// OrderDetails.tsx
import { Ionicons, MaterialIcons } from "@expo/vector-icons";
import { router } from "expo-router";
import React from "react";
import {
  ScrollView,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
} from "react-native";

const orders = [
  {
    status: "Processing",
    date: "01 Sep 2023",
    id: "CWT0012",
    price: 1590,
  },
  {
    status: "Delivered",
    date: "01 Sep 2023",
    id: "CWT0012",
    price: 1590,
  },
];

const handleClose = () => {
  router.back();
};
const OrderDetails = () => {
  const handlePress = (orderId: string) => {
    console.log("Clicked:", orderId);
  };

  return (
    <ScrollView style={styles.container}>
      <TouchableOpacity style={styles.closeButton} onPress={handleClose}>
        <Ionicons name="arrow-back" size={24} color="#fff" />
      </TouchableOpacity>
      <Text style={styles.heading}>Track Order</Text>
      {orders.map((order, index) => (
        <TouchableOpacity
          key={index}
          style={styles.card}
          onPress={() => handlePress(order.id)}
        >
          <View style={styles.row}>
            <Text
              style={[
                styles.status,
                {
                  color: order.status === "Processing" ? "#646CFF" : "#2DD36F",
                },
              ]}
            >
              {order.status}
            </Text>
            <MaterialIcons name="arrow-forward-ios" size={18} color="#ccc" />
          </View>

          <View style={styles.infoBlock}>
            <Text style={styles.label}>Placed on</Text>
            <Text style={styles.value}>{order.date}</Text>
          </View>

          <View style={styles.infoBlock}>
            <Text style={styles.label}>Order ID</Text>
            <Text style={styles.value}>{order.id}</Text>
          </View>

          <View style={styles.priceBlock}>
            <Text style={styles.label}>Price</Text>
            <Text style={styles.value}>{order.price}</Text>
          </View>
        </TouchableOpacity>
      ))}
    </ScrollView>
  );
};

export default OrderDetails;

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: "#0D0D0D",
    paddingHorizontal: 16,
    padding:15
  },
  heading: {
    marginTop: "28%",
    fontSize: 22,
    color: "#fff",
    fontWeight: "600",
    marginBottom: 16,
  },
  card: {
    backgroundColor: "#1A1A1A",
    borderRadius: 12,
    padding: 16,
    marginBottom: 16,
    borderColor: "#333",
    borderWidth: 1,
  },
  row: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    marginBottom: 12,
  },
  status: {
    fontSize: 16,
    fontWeight: "600",
  },
  infoBlock: {
    marginBottom: 8,
  },
  label: {
    fontSize: 12,
    color: "#888",
  },
  value: {
    fontSize: 16,
    color: "#fff",
    fontWeight: "600",
  },
  priceBlock: {
    marginTop: 8,
    alignItems: "flex-end",
  },
  closeButton: {
    position: "absolute",
    top: '7%',
    zIndex: 10,
    backgroundColor: "#333",
    borderRadius: 16,
    height: 32,
    width: 32,
    alignItems: "center",
    justifyContent: "center",
  },
});
