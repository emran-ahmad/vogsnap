import { Ionicons } from '@expo/vector-icons';
import { router } from 'expo-router';
import React from 'react';
import { View, Text, TextInput, StyleSheet, TouchableOpacity, ScrollView } from 'react-native';

const handleClose = () => {
    router.back();
  };

const AddCardForm = () => {
  return (
      <ScrollView style={styles.container}>
           <TouchableOpacity style={styles.closeButton} onPress={handleClose}>
        <Ionicons name="arrow-back" size={24} color="#fff" />
      </TouchableOpacity>
      <Text style={styles.heading}>Add New Card</Text>

      <TextInput placeholder="Cardholders Name" placeholderTextColor="#ccc" style={styles.input} />
      <TextInput placeholder="Card Number" placeholderTextColor="#ccc" style={styles.input} keyboardType="numeric" />

      <Text style={styles.expiryLabel}>Expiry</Text>
      <View style={styles.expiryRow}>
        <TextInput placeholder="Month" placeholderTextColor="#ccc" style={[styles.input, styles.halfInput]} keyboardType="numeric" />
        <TextInput placeholder="Year" placeholderTextColor="#ccc" style={[styles.input, styles.halfInput]} keyboardType="numeric" />
      </View>

      <TextInput placeholder="CVC" placeholderTextColor="#ccc" style={styles.input} keyboardType="numeric" />
      <TextInput placeholder="Billing Address" placeholderTextColor="#ccc" style={styles.input} />

      <TouchableOpacity style={styles.saveButton} onPress={()=>router.back()}>
        <Text style={styles.saveButtonText}>Save Card</Text>
      </TouchableOpacity>
    </ScrollView>
  );
};

export default AddCardForm;

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#0D0D0D',
    padding: 16,
  },
    heading: {
    marginTop:'30%',
    color: '#fff',
    fontSize: 22,
    fontWeight: '600',
    marginBottom: 20,
  },
  input: {
    backgroundColor: '#1A1A1A',
    color: '#fff',
    padding: 14,
    borderRadius: 12,
    marginBottom: 16,
    fontSize: 15,
  },
  expiryLabel: {
    color: '#fff',
    marginBottom: 8,
    fontSize: 15,
  },
  expiryRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
  },
  halfInput: {
    flex: 0.48,
  },
  saveButton: {
    backgroundColor: "#e2e8f0",
    padding: 12,
    borderRadius: 12,
    alignItems: "center",
    marginTop: 20,
  },
  saveButtonText: {
    color: '#000',
    fontSize: 16,
    fontWeight: '600',
    },
    closeButton: {
        position: "absolute",
        top: "9%",
        zIndex: 10,
        backgroundColor: "#333",
        borderRadius: 16,
        height: 32,
        width: 32,
        alignItems: "center",
        justifyContent: "center",
      },
});