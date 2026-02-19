import { StyleSheet } from "react-native";

export const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: "#0D0D0D",
    paddingHorizontal: 16,
  },
  heading: {
    marginTop: '35%',
    fontSize: 22,
    fontWeight: "600",
    color: "#fff",
    marginBottom: 20,
  },
  card: {
    backgroundColor: "#1A1A1A",
    borderRadius: 12,
    padding: 16,
    borderColor: "#333",
    borderWidth: 1,
    marginBottom: 30,
  },
  cardTopRow: {
    flexDirection: "row",
    justifyContent: "space-between",
  },
  name: {
    color: "#fff",
    fontSize: 16,
    fontWeight: "600",
  },
  cardType: {
    color: "#fff",
    fontSize: 14,
    marginTop: 4,
  },
  bold: {
    fontWeight: "700",
  },
  topRight: {
    alignItems: "flex-end",
  },
  cardIcon: {
    width: 32,
    height: 24,
    marginBottom: 6,
  },
  bottomRow: {
    flexDirection: "row",
    justifyContent: "space-between",
    marginTop: 20,
  },
  expText: {
    color: "#fff",
    fontSize: 14,
  },
  addCardButton: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    borderColor: "#fff",
    borderWidth: 1,
    paddingVertical: 12,
    borderRadius: 12,
  },
  addCardText: {
    color: "#fff",
    fontSize: 16,
    fontWeight: "600",
    marginLeft: 8,
  },
  closeButton: {
    position: "absolute",
    top: "17%",
    zIndex: 10,
    backgroundColor: "#333",
    borderRadius: 16,
    height: 32,
    width: 32,
    alignItems: "center",
    justifyContent: "center",
  },
   addBtn: {
    borderColor: "#fff",
    borderWidth: 1,
    paddingVertical: 14,
    borderRadius: 12,
    alignItems: "center",
    marginTop: 8,
    marginBottom: 12,
  },
    addText: {
    color: "#fff",
    fontWeight: "600",
    fontSize: 16,
  },
});
