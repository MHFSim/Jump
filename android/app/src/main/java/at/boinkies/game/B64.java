package at.boinkies.game;

/** Kleines Base64 (java.util.Base64 gibt es erst ab Android 8). */
final class B64 {
    private static final char[] A = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/".toCharArray();
    static String enc(byte[] d) {
        StringBuilder s = new StringBuilder();
        for (int i = 0; i < d.length; i += 3) {
            int n = (d[i] & 255) << 16 | (i + 1 < d.length ? (d[i + 1] & 255) << 8 : 0) | (i + 2 < d.length ? d[i + 2] & 255 : 0);
            s.append(A[n >> 18]).append(A[n >> 12 & 63]).append(i + 1 < d.length ? A[n >> 6 & 63] : '=').append(i + 2 < d.length ? A[n & 63] : '=');
        }
        return s.toString();
    }
    private B64() { }
}
