import app.freerouting.Freerouting;
import app.freerouting.board.facade.BasicBoard;
import app.freerouting.io.BoardReadResult;
import app.freerouting.io.specctra.DsnReader;
import java.io.FileInputStream;
public class SerProbe {
  public static void main(String[] a) throws Exception {
    Freerouting.globalSettings = new app.freerouting.settings.GlobalSettings();
    for (String f : a) {
      BoardReadResult r = DsnReader.readBoard(new FileInputStream(f), null, null);
      BasicBoard b = ((BoardReadResult.Success) r).board();
      byte[] full = b.serialize(false), basic = b.serialize(true);
      BasicBoard copy = BasicBoard.deserialize(full);
      System.out.println(f + ": full " + full.length + " B, basic " + basic.length + " B, hash " + b.getHash()
          + ", copy items " + copy.getTraces().size());
    }
  }
}
