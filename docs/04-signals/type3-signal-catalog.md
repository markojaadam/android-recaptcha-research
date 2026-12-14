# Type-3 signal catalog

The paired run contains 21 records in the order below. Names and value labels are the working interpretation of the decoded typed fields and observed host calls. The record IDs, ordering, and plaintext/ciphertext equality were checked in one paired run; the labels should not be treated as a server-defined schema.

| Order | ID | Working name | Decoded value labels |
| ---: | ---: | --- | --- |
| 1 | 12 | `battery` | `health`, `level`, `plugged`, `present`, `scale`, `status`, `technology`, `temperature_tenths_c`, `voltage_mv` |
| 2 | 22 | `telephony_sim` | `sim_operator_name`, `sim_operator`, `sim_state` |
| 3 | 18 | `currency` | `currency_code` |
| 4 | 11 | `android_build` | `manufacturer`, `model`, `device`, `hardware`, `fingerprint`, `product`, `board`, `brand`, `supported_abis`, `build_time`, `build_id`, `bootloader`, `display`, `build_type`, `tags` |
| 5 | 34 | `settings_state` | `accessibility_enabled`, `adb_enabled`, `enabled_accessibility_services`, `boot_count` |
| 6 | 28 | `clocks` | `uptime_ms`, `elapsed_realtime_ms`, `epoch_ms` |
| 7 | 21 | `input_methods` | `default_input_method`, `enabled_input_methods` |
| 8 | 36 | `package_installation` | `installer_package`, `first_install_time_ms`, `long_version_code` |
| 9 | 30 | `environment_probe` | `result` |
| 10 | 16 | `formatted_time` | `formatted_datetime` |
| 11 | 15 | `locale` | `iso3_language`, `country` |
| 12 | 10 | `android_sdk` | `sdk_int_string` |
| 13 | 29 | `localhost_socket_probes` | Opaque/empty value list in the current mapping |
| 14 | 32 | `process_timing` | `elapsed_cpu_time_ms`, `process_start_elapsed_realtime_ms`, `process_start_uptime_ms` |
| 15 | 23 | `default_proxy` | `proxy` |
| 16 | 13 | `memory` | `total_mem_bytes`, `avail_mem_bytes` |
| 17 | 8 | `screen_brightness` | `brightness` |
| 18 | 20 | `display` | `height_px`, `width_px`, `orientation` |
| 19 | 27 | `data_partition_storage` | `available_normalized`, `total_normalized` |
| 20 | 19 | `timezone` | `timezone_id` |
| 21 | 9 | `audio_volumes` | `system`, `music`, `voice_call`, `alarm` |

## Interpretation

The values span battery and SIM state, Android build identity, settings, clocks, input methods, installation metadata, locale and currency, process timing, proxy, memory, display, storage, timezone, and audio levels. This breadth explains the VM’s reflection-heavy host boundary: the bytecode collects Android/JVM values rather than merely encrypting one static payload.

Signal 28 carries uptime, elapsed realtime, and epoch milliseconds. The 42 `nanoTime()` calls in the fixed run provide 21 start/end pairs used for timing. The two MLG batches log timings for only 18 Type-3 IDs; records 20, 19, and 9 still occur in MRR. The difference is described in the [MLG batch map](../05-telemetry/mlg-batches.md).

The catalog does not include device-specific values, identifiers, or a token. The [Type-3 chapter](type3.md) explains how the 21 record bytes were compared and why raw protobuf wrapper equality is a separate check.
