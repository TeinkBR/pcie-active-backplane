import java.io.*; import java.net.*; import java.nio.file.*; import java.util.*; import java.lang.reflect.*;
public class ListSer {
  public static void main(String[] a) throws Exception {
    Path root = Paths.get(a[0]);
    List<URL> urls = new ArrayList<>(); urls.add(root.toUri().toURL());
    for (int i = 1; i < a.length; i++) urls.add(Paths.get(a[i]).toUri().toURL());
    URLClassLoader cl = new URLClassLoader(urls.toArray(new URL[0]), ListSer.class.getClassLoader());
    TreeSet<String> out = new TreeSet<>(); int fail = 0;
    try (var s = Files.walk(root)) {
      for (Path p : (Iterable<Path>) s.filter(x -> x.toString().endsWith(".class"))::iterator) {
        String n = root.relativize(p).toString().replace('/', '.').replaceAll("\\.class$", "");
        try {
          Class<?> c = Class.forName(n, false, cl);
          if (Serializable.class.isAssignableFrom(c) && !c.isInterface()) {
            out.add(c.getName());
            // field types that are JDK serializable classes (arrays, enums, collections)
            for (Class<?> k = c; k != null; k = k.getSuperclass())
              for (Field f : k.getDeclaredFields()) {
                if (Modifier.isStatic(f.getModifiers()) || Modifier.isTransient(f.getModifiers())) continue;
                Class<?> t = f.getType();
                if (t.isArray()) out.add(t.getName());
              }
          }
        } catch (Throwable e) { fail++; }
      }
    }
    out.forEach(System.out::println);
    System.err.println("classes not loadable: " + fail);
  }
}
