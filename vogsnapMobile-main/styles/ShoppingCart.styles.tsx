import { StyleSheet } from "react-native";

export const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: "#111",
    padding: 5,
  },
  subheading: {
    fontSize: 14,
    color: "#aaa",
    marginBottom: 20,
  },
  itemContainer: {
    flexDirection: "row",
    backgroundColor: "#1a1a1a",
    borderRadius: 10,
    padding: 10,
    marginBottom: 15,
    alignItems: "center",
  },

  image: {
    width: 80,
    height: 80,
    borderRadius: 10,
  },
  details: {
    flex: 1,
    marginLeft: 10,
  },
  title: {
    fontSize: 16,
    fontWeight: "600",
    color: "#fff",
  },
  text: {
    fontSize: 13,
    color: "#aaa",
  },
  price: {
    fontSize: 15,
    fontWeight: "600",
    color: "#fff",
    marginTop: 4,
  },
  quantityControls: {
    flexDirection: "row",
    alignItems: "center",
  },
  iconBtn: {
    backgroundColor: "#1E1E1E",
    borderRadius: 999,
    padding: 6,
    marginHorizontal: 4,
  },
  quantity: {
    fontSize: 15,
    fontWeight: "600",
    color: "#fff",
  },
  summary: {
    marginTop: 30,
    marginBottom: 20,
  },
  row: {
    flexDirection: "row",
    justifyContent: "space-between",
    marginVertical: 4,
  },
  total: {
    fontSize: 18,
    fontWeight: "700",
    color: "#fff",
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
  buttonText: {
    color: "white",
    fontSize: 16,
    fontWeight: "600",
  },
  arrow: {
    marginLeft: 10,
  },
});
