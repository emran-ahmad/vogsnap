import {
  AntDesign,
  Feather,
  Ionicons,
  MaterialIcons,
} from "@expo/vector-icons";
import { router } from "expo-router";
import React from "react";
import {
  Alert,
  Image,
  ScrollView,
  Text,
  TouchableOpacity,
  View,
} from "react-native";
import { styles } from "../../styles/Paymentdetails.styles";

const handlePlaceOrder = () => {
  Alert.alert(
    "Order Placed",
    "Your order has been successfully placed!",
    [
      {
        text: "OK",
        onPress: () => {
          // Replace history instead of pushing a new one
          router.replace('/screens/OrderHistory');
        }
      }
    ]
  );
};

const PaymentDetails = () => {
  const handleDelete = () => {
    console.log("Delete card");
  };

  const handleAddCard = () => {
    router.push('/screens/AddCardForm')
  };
  const handleClose = () => {
    router.back();
  };

  return (
    <ScrollView style={styles.container}>
      <TouchableOpacity style={styles.closeButton} onPress={handleClose}>
        <Ionicons name="arrow-back" size={24} color="#fff" />
      </TouchableOpacity>
      <Text style={styles.heading}>Payment Details</Text>

      <View style={styles.card}>
        <View style={styles.cardTopRow}>
          <View>
            <Text style={styles.name}>Mazhar irshad</Text>
            <Text style={styles.cardType}>
              VISA Debit (<Text style={styles.bold}>**** **** **** 8787</Text>)
            </Text>
          </View>

          <View style={styles.topRight}>
            <Image
              source={{
                uri: "https://img.icons8.com/color/48/mastercard-logo.png",
              }}
              style={styles.cardIcon}
            />
            <MaterialIcons name="radio-button-checked" size={20} color="#fff" />
          </View>
        </View>

        <View style={styles.bottomRow}>
          <Text style={styles.expText}>EXP : 08/26</Text>
          <TouchableOpacity onPress={handleDelete}>
            <Feather name="trash-2" size={22} color="red" />
          </TouchableOpacity>
        </View>
      </View>

      <TouchableOpacity style={styles.addCardButton} onPress={handleAddCard}>
        <AntDesign name="pluscircleo" size={20} color="#fff" />
        <Text style={styles.addCardText}>Add Card</Text>
      </TouchableOpacity>
      <TouchableOpacity
                style={styles.addBtn}
                onPress={handlePlaceOrder}
              >
                <Text style={styles.addText}>
                  Place Order  <Feather name="check" size={20} color="green" />
                </Text>
              </TouchableOpacity>
    </ScrollView>
  );
};

export default PaymentDetails;

