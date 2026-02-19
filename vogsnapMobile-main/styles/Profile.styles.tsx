import { StyleSheet } from 'react-native';

export const styles = StyleSheet.create({
  background: {
    flex: 1,
  },
  overlay: {
    flex: 1,
    backgroundColor: 'rgba(0,0,0,0.6)',
    justifyContent: 'center',
    alignItems: 'center',
  },
  container: {
    alignItems: 'center',
  },
  logo: {
    fontSize: 40,
    fontWeight: 'bold',
    color: '#fff',
    marginBottom: 50,
    marginTop: '-20%',
  },
  button: {
    backgroundColor: 'white',
    padding: 16,
    borderRadius: 30,
    alignItems: 'center',
    marginTop: 10,
  },
  buttonText: {
    color: '#000',
    fontWeight: '500',
    fontSize: 16,
    width: '100%',
    textAlign: 'center',
  },
  loaderContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },

  comingSoonText: {
    color: 'white',
    fontSize: 16,
    textAlign: 'center',
    marginBottom: 20,
  },
  chooseRoleText: {
    color: 'white',
    fontSize: 18,
    textAlign: 'center',
    marginBottom: 20,
  },
  buttonOutline: {
    borderColor: 'white',
    borderWidth: 1,
    borderRadius: 25,
    paddingVertical: 12,
    paddingHorizontal: 24,
    marginVertical: 6,
  },
  
  title: {
    fontSize: 24,
    color: 'white',
    marginBottom: 32,
    fontWeight: 'bold',
    textAlign: 'center',
  },
  roleButton: {
    backgroundColor: '#1e1e1e',
    paddingVertical: 14,
    paddingHorizontal: 24,
    borderRadius: 8,
    marginBottom: 16,
    width: '80%',
  },
  roleText: {
    color: 'white',
    fontSize: 18,
    textAlign: 'center',
  },
  subtitle: {
    color: 'white',
    fontSize: 20,
    marginBottom: 16,
    textAlign: 'center',
  },
  infoText: {
    color: '#ccc',
    fontSize: 14,
    textAlign: 'center',
  },
  backButton: {
    paddingVertical: 10,
    paddingHorizontal: 16,
  },
  backText: {
    color: '#4da6ff',
    fontSize: 16,
  },
});
