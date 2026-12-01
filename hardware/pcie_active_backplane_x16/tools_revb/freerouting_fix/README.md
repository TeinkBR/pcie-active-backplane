# Freerouting 2.5.0 native CLI: serialization fix

The released macOS arm64 native CLI (`freerouting-cli-2.5.0-macos-arm64`) aborts the routing thread as soon as the autorouter starts:

```
UnsupportedFeatureError: SerializationConstructorAccessor class not found for declaringClass:
  app.freerouting.board.model.items.ComponentOutline
  at BoardSnapshotManager.serialize -> BasicBoard.getHash -> AutorouteBatchLoop.run
```

**Cause:** `AutorouteBatchLoop` hashes the board on every pass by Java-serializing it (`ObjectOutputStream`). A GraalVM native image can serialize only the classes listed as `"serializable": true` in its reachability metadata. Freerouting's `reachability-metadata.json` listed 82 such classes, traced from a simple board. Item types that only appear on real boards were missing: `ComponentOutline`, `ObstacleArea`, `ComponentObstacleArea`, `ViaObstacleArea`, and others. Stripping outlines from the DSN only moved the crash on to `ObstacleArea`.

**Fix:** register every serializable class, rebuild.
1. `ListSer.java` loads every compiled Freerouting class (`build/classes/java/main`) and prints each concrete class that implements `java.io.Serializable` (309 classes), plus array field types.
2. `SerProbe.java` loads a DSN with `DsnReader.readBoard`, then runs `serialize(false)`, `serialize(true)`, `deserialize` and `getHash`. Running it on the JVM with `-agentlib:native-image-agent=config-output-dir=…` records the JDK types the board's object graph uses, such as `LinkedList`, `Vector`, `ConcurrentSkipListMap`, `ReentrantLock` and the primitive arrays.
3. `merge_metadata.py` merges both lists, plus common collections and boxed types, into `src/main/resources/META-INF/native-image/reachability-metadata.json`. That raised the serializable types from 82 to 355.
4. `./gradlew nativeCompile`, using GraalVM CE 25.0.2 (`JAVA_HOME`), builds `build/native/nativeCompile/freerouting-cli`. The build takes about 1 minute.

**Check:** on this board's DSN (outlines kept), the rebuilt CLI enters the routing stage and keeps routing. The stock binary crashes at that point.

The Freerouting source, GraalVM and the binary live in the git-ignored `rev-b-inputs/tools/vendor/`. Only these scripts are kept in the repo.
