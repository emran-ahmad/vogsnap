import { StyleSheet } from "react-native";

export const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: "#0D0D0D",
    padding: 16,
  },
  heading: {
    marginTop: "30%",
    fontSize: 22,
    fontWeight: "bold",
    color: "#fff",
    marginBottom: 10,
  },
  headingPayment: {
    marginTop: "10%",
    fontSize: 22,
    fontWeight: "bold",
    color: "#fff",
    marginBottom: 10,
  },
  card: {
    backgroundColor: "#1A1A1A",
    borderRadius: 12,
    padding: 16,
    marginBottom: 14,
  },
  row: {
    flexDirection: "row",
    justifyContent: "space-between",
  },
  name: {
    color: "#fff",
    fontSize: 14,
    fontWeight: "bold",
  },
  phone: {
    color: "#fff",
    fontWeight: "bold",
    fontSize: 13,
    marginTop: 2,
  },
  address: {
    color: "#ccc",
    marginTop: 8,
    fontSize: 14,
  },
  radio: {
    width: 20,
    height: 20,
    borderRadius: 10,
    borderWidth: 2,
    borderColor: "#888",
    marginTop: 4,
  },
  selectedRadio: {
    borderColor: "white",
    backgroundColor: "green",
  },
  actionRow: {
    flexDirection: "row",
    justifyContent: "flex-end",
    marginTop: 16,
  },
  trashIcon: {
    marginLeft: 16,
  },
  addBtn: {
    borderColor: "#fff",
    borderWidth: 1,
    paddingVertical: 14,
    borderRadius: 12,
    alignItems: "center",
    marginTop: 8,
   
  },
  addText: {
    color: "#fff",
    fontWeight: "600",
    fontSize: 16,
  },
  backButton: {
    position: "absolute",
    top: 60,
    left: 10,
    zIndex: 10,
    backgroundColor: "#333",
    borderRadius: 16,
    height: 32,
    width: 32,
    alignItems: "center",
    justifyContent: "center",
  },

  city: {
    fontSize: 14,
    color: "#555",
    marginTop: 4,
  },
  zipCode: {
    fontSize: 14,
    color: "#555",
    marginBottom: 8,
  },
  arrow: {
    marginLeft: 10,
  },
  button: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    borderColor: "#fff",
    borderWidth: 1,
    paddingVertical: 12,
    borderRadius: 12,
    backgroundColor: "#1E1E1E",
  },
});
