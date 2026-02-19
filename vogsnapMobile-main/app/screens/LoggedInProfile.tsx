import { Ionicons, MaterialIcons } from "@expo/vector-icons";
import * as ImagePicker from "expo-image-picker";
import React, { FC, useEffect, useState } from "react";
import {
  ActivityIndicator,
  Alert,
  Image,
  Text,
  TextInput,
  TouchableOpacity,
  View,
} from "react-native";
import ProfileLikeTab from "../../components/profileLikeTab";
import ProfileMore from "../../components/ProfileMore";
import ShoppingCart from "../../components/ShoppingCart";
import { useAuth } from "../../contexts/AuthContext";
import { styles } from "../../styles/loggedInProfile.styles";

const LoggedInProfile: FC = () => {
  const {
    user,
    signOut,
    loading: authLoading,
    updateProfileName,
    updateProfilePhoto,
  } = useAuth();
  const [editing, setEditing] = useState(false);
  const [newName, setNewName] = useState(user?.name ?? "");
  const [photoUri, setPhotoUri] = useState<string | null>(user?.photoURL ?? null);
  const [selectedTab, setSelectedTab] = useState<"likes" | "cart" | "more">("cart");
  const [refreshKey, setRefreshKey] = useState(0);

  useEffect(() => {
    if (user) {
      setNewName(user.name);
      setPhotoUri(user.photoURL ?? null);
    }
  }, [user]);

  useEffect(() => {
    (async () => {
      const { status } = await ImagePicker.requestMediaLibraryPermissionsAsync();
      if (status !== "granted") {
        Alert.alert("Permission required", "Camera roll access is required to change your photo.");
      }
    })();
  }, []);

  const pickImage = async () => {
    const result = await ImagePicker.launchImageLibraryAsync({
      mediaTypes: 'images',
      allowsEditing: true,
      aspect: [1, 1],
      quality: 1,
    });
    if (!result.canceled && result.assets.length > 0) {
      setPhotoUri(result.assets[0].uri);
    }
  };

  const saveName = async () => {
    if (!newName.trim()) return;
    await updateProfileName(newName.trim());
    setEditing(false);
  };



  const handleLogout = async () => {
    await signOut();
    // router.replace is handled by RootLayout: user==null → signInScreen
  };

  const handleTabPress = (tab: "likes" | "cart" | "more") => {
    if (selectedTab === tab) setRefreshKey(k => k + 1);
    else setSelectedTab(tab);
  };

  if (authLoading) {
    return (
      <View style={[styles.container, { justifyContent: "center", alignItems: "center" }]}>
        <ActivityIndicator size="large" />
      </View>
    );
  }

  if (!user) {
    return (
      <View style={[styles.container, { justifyContent: "center", alignItems: "center" }]}>
        <Text style={{ color: "white" }}>No user found. Please sign in.</Text>
      </View>
    );
  }

  return (
    <View style={styles.container}>
      {/* Header */}
      <View style={styles.header}>
        <View>
          <Image
            source={{ uri: photoUri || "https://via.placeholder.com/150" }}
            style={styles.avatar}
          />
          <TouchableOpacity style={styles.cameraButton} onPress={pickImage}>
            <Ionicons name="camera" size={20} color="black" />
          </TouchableOpacity>
         
        </View>

        <View style={styles.nameBlock}>
          {editing ? (
            <TextInput
              style={styles.nameInput}
              value={newName}
              onChangeText={setNewName}
              placeholder="New name"
              placeholderTextColor="#888"
              onSubmitEditing={saveName}
              returnKeyType="done"
              autoFocus
            />
          ) : (
            <View style={styles.nameRow}>
              <Text style={styles.username}>{user.name}</Text>
              <TouchableOpacity onPress={() => setEditing(true)}>
                <MaterialIcons name="edit" size={20} color="white" style={styles.editIcon} />
              </TouchableOpacity>
            </View>
          )}
          <Text style={styles.email}>{user.email}</Text>
        </View>
      </View>

      {/* Tabs */}
      <View style={styles.tabs}>
        {(["likes", "cart", "more"] as const).map(tab => (
          <TouchableOpacity key={tab} style={styles.tabItem} onPress={() => handleTabPress(tab)}>
            <Ionicons
              name={tab === "likes" ? "heart" : tab === "cart" ? "cart" : "ellipsis-horizontal"}
              size={24}
              color={selectedTab === tab ? "white" : "#777"}
            />
            {selectedTab === tab && <View style={styles.tabUnderline} />}
          </TouchableOpacity>
        ))}
      </View>

      {/* Tab Content */}
      <View style={{ flex: 1 }}>
        {selectedTab === "likes" && <ProfileLikeTab key={`likes-${refreshKey}`} />}
        {selectedTab === "cart" && <ShoppingCart key={`cart-${refreshKey}`} />}
        {selectedTab === "more" && <ProfileMore key={`more-${refreshKey}`} />}
      </View>

    </View>
  );
};

export default LoggedInProfile;
