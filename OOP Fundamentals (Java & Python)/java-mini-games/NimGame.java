import java.util.Random;
import java.util.Scanner;

public class NimGame {
    public static void main(String[] args) {
        Scanner scanner = new Scanner(System.in);
        Random random = new Random();

        System.out.println("Masukkan maksimum jumlah stik:");
        int maxSticks = scanner.nextInt();
        
        // Ubah bagian ini: inisialisasi jumlah stik secara acak dari 1 sampai maxSticks
        int totalSticks = random.nextInt(maxSticks) + 1;

        System.out.println("Jumlah stik yang dimainkan: " + totalSticks);
        boolean playerTurn = true;

        while (totalSticks > 0) {
            System.out.println("Sisa stik: " + totalSticks);
            int sticksTaken;

            if (playerTurn) {
                System.out.print("Ambil 1 sampai 3 stik: ");
                sticksTaken = scanner.nextInt();
                while (sticksTaken < 1 || sticksTaken > 3 || sticksTaken > totalSticks) {
                    System.out.print("Input tidak valid. Ambil 1 sampai 3 stik: ");
                    sticksTaken = scanner.nextInt();
                }
            } else {
                sticksTaken = Math.min(3, totalSticks); // strategi komputer sederhana
                System.out.println("Komputer mengambil " + sticksTaken + " stik.");
            }

            totalSticks -= sticksTaken;
            playerTurn = !playerTurn;
        }

        if (playerTurn) {
            System.out.println("Komputer menang!");
        } else {
            System.out.println("Kamu menang!");
        }

        scanner.close();
    }
}
