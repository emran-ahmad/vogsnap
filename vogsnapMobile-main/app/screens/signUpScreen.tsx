import { AntDesign, Entypo, FontAwesome, Ionicons } from "@expo/vector-icons";
import { useNavigation } from "@react-navigation/native";
import { router } from "expo-router";
import React, { JSX } from "react";
import {
  Alert,
  GestureResponderEvent,
  ImageBackground,
  Linking,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
} from "react-native";

export const options = {
  headerShown: false,
};

const LoginScreen = () => {
  const navigation = useNavigation();

  const handleGoogleSignIn = () => {
    console.log("Google sign-in triggered");
    Alert.alert("Sign up", "Google sign-in triggered");
  };

  const handlePhoneSignIn = () => {
    console.log("Phone sign-in triggered");
    Alert.alert("Sign up", "Phone sign-in triggered");
  };

  const handleEmailSignUp = () => {
    console.log("Email sign-up triggered");
    router.replace("/screens/EmailSignUpScreen");
  };

  const handleSignIn = () => {
    console.log("sign in triggered");
    router.replace("/screens/signInScreen");
  };

  const handlePress = (url: string) => () => {
    Linking.openURL(url);
  };

  const handleClose = () => {
    router.back();
  };

  return (
    <ImageBackground
      source={require("../../assets/images/login.jpg")}
      style={styles.background}
      resizeMode="cover"
    >
      <View style={styles.overlay}>
        <TouchableOpacity style={styles.closeButton} onPress={handleClose}>
          <Ionicons name="close" size={24} color="#fff" />
        </TouchableOpacity>

        <Text style={styles.title}>VogSnap</Text>
        <Text style={styles.subtitle}>Sign Up</Text>

        <AuthButton
          icon={<AntDesign name="google" size={20} color="#DB4437" />}
          text="Continue with Google"
          onPress={handleGoogleSignIn}
        />
        <AuthButton
          icon={<FontAwesome name="phone" size={20} color="#3b5998" />}
          text="Continue with Phone"
          onPress={handlePhoneSignIn}
        />
        <AuthButton
          icon={<Entypo name="mail" size={20} color="black" />}
          text="Create account with Email"
          onPress={handleEmailSignUp}
        />

        <Text style={styles.terms}>
          By registering you agree to our{" "}
          <Text style={styles.link} onPress={handlePress("#")}>
            Terms of Use
          </Text>{" "}
          and{" "}
          <Text style={styles.link} onPress={handlePress("#")}>
            Privacy Policy
          </Text>
        </Text>

        <Text style={styles.signinText}>
          Already have an account?{" "}
          <Text style={styles.link} onPress={handleSignIn}>
            Log In
          </Text>
        </Text>
      </View>
    </ImageBackground>
  );
};

interface AuthButtonProps {
  icon: JSX.Element;
  text: string;
  onPress?: (event: GestureResponderEvent) => void;
}

const AuthButton: React.FC<AuthButtonProps> = ({ icon, text, onPress }) => (
  <TouchableOpacity style={styles.button} onPress={onPress}>
    {icon}
    <Text style={styles.buttonText}>{text}</Text>
  </TouchableOpacity>
);

const styles = StyleSheet.create({
  title: {
    color: 'white',
    fontSize: 36,
    fontWeight: 'bold',
    textAlign: 'center',
    marginBottom: 8,
  },
  subtitle: {
    color: 'white',
    fontSize: 24,
    textAlign: 'center',
    marginBottom: 40,
  },
  background: { flex: 1 },
  overlay: {
    flex: 1,
    position: "relative",
    backgroundColor: "rgba(0,0,0,0.6)",
    justifyContent: "center",
    alignItems: "center",
    paddingHorizontal: 24,
  },
  closeButton: {
    position: "absolute",
    top: 60,
    right: 10,
    zIndex: 10,
    backgroundColor: "#333",
    borderRadius: 16,
    height: 32,
    width: 32,
    alignItems: "center",
    justifyContent: "center",
  },
  logo: { fontSize: 40, fontWeight: "bold", color: "#fff", marginBottom: 50 },
  button: {
    flexDirection: "row",
    backgroundColor: "#fff",
    paddingVertical: 14,
    paddingHorizontal: 20,
    borderRadius: 30,
    alignItems: "center",
    width: "100%",
    marginVertical: 8,
  },
  buttonText: { marginLeft: 12, fontSize: 16, color: "#000" },
  terms: { textAlign: "center", color: "#ccc", fontSize: 12, marginTop: 20 },
  link: { color: "#00D6D0", textDecorationLine: "underline" },
  signinText: { color: "#ccc", marginTop: 10, fontSize: 13 },
});

export default LoginScreen;