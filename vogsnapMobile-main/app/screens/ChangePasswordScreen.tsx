import { Ionicons } from '@expo/vector-icons';
import { router } from 'expo-router';
import { EmailAuthProvider, getAuth, reauthenticateWithCredential, updatePassword } from 'firebase/auth';
import React, { useState } from 'react';
import { Alert, Text, TextInput, TouchableOpacity, View } from 'react-native';
import { styles } from '../../styles//ChangePasswordScreen.styles';

const handleClose = () => {
  router.back();
};

const ChangePasswordScreen = () => {
  const [currentPassword, setCurrentPassword] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [loading, setLoading] = useState(false);

  const [showCurrent, setShowCurrent] = useState(false);
  const [showNew, setShowNew] = useState(false);
  const [showConfirm, setShowConfirm] = useState(false);

  const handleChangePassword = async () => {
    if (!currentPassword || !newPassword || !confirmPassword) {
      Alert.alert('Error', 'Please fill in all fields.');
      return;
    }

    if (newPassword !== confirmPassword) {
      Alert.alert('Error', 'New passwords do not match.');
      return;
    }

    if (newPassword.length < 6) {
      Alert.alert('Error', 'Password must be at least 6 characters.');
      return;
    }

    const auth = getAuth();
    const user = auth.currentUser;

    if (!user || !user.email) {
      Alert.alert('Error', 'No user is currently signed in.');
      return;
    }

    setLoading(true);

    const credential = EmailAuthProvider.credential(user.email, currentPassword);

    try {
      await reauthenticateWithCredential(user, credential);
      await updatePassword(user, newPassword);

      Alert.alert('Success', 'Password has been updated.');
      setCurrentPassword('');
      setNewPassword('');
      setConfirmPassword('');
      router.back();
    } catch (error: any) {
      console.log('Password change error:', error);
      if (error.code === 'auth/wrong-password') {
        Alert.alert('Error', 'Current password is incorrect.');
      } else {
        Alert.alert('Error', error.message || 'Failed to change password.');
      }
    } finally {
      setLoading(false);
    }
  };

  const isFormInvalid =
    !currentPassword ||
    !newPassword ||
    !confirmPassword ||
    newPassword !== confirmPassword;

  const renderPasswordInput = (
    value: string,
    onChange: (text: string) => void,
    placeholder: string,
    show: boolean,
    toggleShow: () => void,
    accessibilityLabel: string
  ) => (
    <View style={styles.inputWrapper}>
      <TextInput
        placeholder={placeholder}
        placeholderTextColor="#999"
        secureTextEntry={!show}
        style={styles.input}
        value={value}
        onChangeText={onChange}
        accessible
        accessibilityLabel={accessibilityLabel}
      />
      <TouchableOpacity onPress={toggleShow} style={styles.eyeIcon}>
        <Ionicons name={show ? 'eye-off' : 'eye'} size={22} color="#999" />
      </TouchableOpacity>
    </View>
  );

  return (
    <View style={styles.container}>
      <TouchableOpacity
        style={styles.closeButton}
        onPress={handleClose}
        accessible
        accessibilityLabel="Go back"
      >
        <Ionicons name="arrow-back" size={24} color="#fff" />
      </TouchableOpacity>

      <Text style={styles.heading}>Change Password</Text>

      {renderPasswordInput(
        currentPassword,
        setCurrentPassword,
        'Current Password',
        showCurrent,
        () => setShowCurrent(!showCurrent),
        'Current Password Input'
      )}

      {renderPasswordInput(
        newPassword,
        setNewPassword,
        'New Password',
        showNew,
        () => setShowNew(!showNew),
        'New Password Input'
      )}

      {renderPasswordInput(
        confirmPassword,
        setConfirmPassword,
        'Confirm New Password',
        showConfirm,
        () => setShowConfirm(!showConfirm),
        'Confirm New Password Input'
      )}

      <TouchableOpacity
        style={styles.button}
        onPress={handleChangePassword}
        disabled={loading || isFormInvalid}
        accessible
        accessibilityLabel="Save password changes"
      >
        <Text style={styles.buttonText}>
          {loading ? 'Saving...' : 'Save Changes'}
        </Text>
      </TouchableOpacity>
    </View>
  );
};

export default ChangePasswordScreen;
