import { StyleSheet } from "react-native";

export const styles = StyleSheet.create({
  container: {
    marginTop: '5%',
    flexGrow: 1,
    backgroundColor: "#111",
    padding: 15,
  },
  title: {
    marginTop: "30%",
    fontSize: 22,
    fontWeight: "bold",
    color: "#fff",
    marginBottom: 10,
  },
  section: {
    fontSize: 16,
    fontWeight: "600",
    color: "#ccc",
    marginTop: 15,
    marginBottom: 5,
  },
  input: {
    backgroundColor: "#222",
    color: "#fff",
    padding: 12,
    borderRadius: 10,
    borderColor: "#333",
    borderWidth: 1,
    marginBottom: 10,
  },
  pickerContainer: {
    backgroundColor: "#222",
    borderRadius: 10,
    borderWidth: 1,
    borderColor: "#333",
    marginBottom: 10,
    overflow: "hidden",
    position: "relative",
    height: "20%",
  },
  picker: {
    color: "#fff",
    height: 50,
    paddingLeft: 10,
    marginTop: "-22%",
  },
  pickerIcon: {
    position: "absolute",
    right: 10,
    top: 15,
    pointerEvents: "none",
  },
  button: {
    borderColor: "#fff",
    borderWidth: 1,
    paddingVertical: 14,
    borderRadius: 12,
    alignItems: "center",
    marginTop: 8,
    marginBottom: 32,
  },
  buttonText: {
    color: "white",
    fontWeight: "bold",
  },
  closeButton: {
    position: "absolute",
    top: 50,
    left: 10,
    zIndex: 10,
    backgroundColor: "#333",
    borderRadius: 16,
    height: 32,
    width: 32,
    alignItems: "center",
    justifyContent: "center",
  },
  editIcon: {
    position: 'absolute',
    right: 10,
    top: '50%',
    transform: [{ translateY: -12 }], // Adjusts to vertically center the icon
    zIndex: 1, // Ensures the icon is above the input field
  },
    inputContainer: {
    position: 'relative',

  },
});
