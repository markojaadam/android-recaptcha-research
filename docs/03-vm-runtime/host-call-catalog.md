# Host-call families in the fixed Type-3 run

The strict run contains 219 reflected host calls across 58 method descriptors. This table groups the largest families and the Android state they introduce into VM execution. Counts refer to one bootstrap/setup/Type-3 sequence, not to all possible VM images.

| Host method family | Calls | Why it matters |
| --- | ---: | --- |
| `System.nanoTime()` | 42 | Start/end timing pairs for 21 signals |
| `Class.getField(String)` | 30 | Resolves Android/JVM fields dynamically |
| `Field.get(Object)` | 30 | Reads resolved values through reflection |
| `HashMap.get(Object)` | 16 | Reads setup-populated persistent context |
| `Class.getConstructor(Class[])` | 10 | Resolves constructors and parameter types |
| `Constructor.newInstance(Object[])` | 10 | Builds host objects with converted arguments |
| `Intent.getIntExtra(String,int)` | 7 | Reads event/device state with defaults |
| `Context.getPackageManager()` | 6 | Accesses package metadata |
| `PackageManager.getPackageInfo(String,int)` | 6 | Reads app version/install information |
| `AudioManager.getStreamVolume(int)` | 4 | Produces the audio-volume signal values |
| Other methods (48 descriptors) | 58 | Settings, resources, process clocks, environment, locale, display, memory, storage, and other values |

Eight calls in the recorded sequence produced exceptions. The replay compares those outcomes as part of the call boundary. An exception is not interchangeable with a null result. A host profile can replace a sequential log only after it preserves method semantics, converted arguments, object identity, and time-dependent values. The [host-boundary chapter](host-boundary.md) describes these requirements; [trace and replay](trace-replay.md) describes the strict comparison.
