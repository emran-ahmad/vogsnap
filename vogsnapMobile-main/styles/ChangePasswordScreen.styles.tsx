import { StyleSheet } from 'react-native';

export const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#0D0D0D',
    padding: 16,
    justifyContent: 'center',
  },
  heading: {
    fontSize: 22,
    fontWeight: '600',
    color: '#fff',
    marginBottom: 30,
    marginTop: "-83%",
  },
  input: {
    backgroundColor: '#1A1A1A',
    color: '#fff',
    borderRadius: 12,
    padding: 14,
    marginBottom: 16,
    fontSize: 16,
  },
  button: {
    backgroundColor: "#e2e8f0",
    padding: 12,
    borderRadius: 12,
    alignItems: "center",
    marginTop: 20,
  },
  buttonText: {
    fontSize: 16,
    color: '#000',
    fontWeight: '600',
  },
  closeButton: {
    position: "absolute",
    top: "7%",
    zIndex: 10,
    backgroundColor: "#333",
    borderRadius: 16,
    height: 32,
    width: 32,
    left: 15,
    alignItems: "center",
    justifyContent: "center",
  },
  inputWrapper: {
    position: 'relative',
  
  },
  eyeIcon: {
    position: 'absolute',
    right: 12,
    top: 14,
  },
  
});
