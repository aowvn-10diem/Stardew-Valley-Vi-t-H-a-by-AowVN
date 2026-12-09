// Trinh cai viet hoa Stardew Valley (AowVN). Tu do thu muc game Steam / GOG / Epic, sao luu file goc, chep ban viet hoa, go bo duoc.
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Text;
using System.Text.Json;
using System.Text.RegularExpressions;
using Microsoft.Win32;

static class P
{
    const string GameVersion = "1.6.15";          // ban game ma goi viet hoa nay khop
    const string BackupDir = "Content.vihoa-goc";  // sao luu file goc (nam canh Content)
    const string Marker = "vihoa-aowvn.json";

    static int Main(string[] args)
    {
        Console.OutputEncoding = Encoding.UTF8; Console.InputEncoding = Encoding.UTF8;
        Console.WriteLine("=== Việt hóa Stardew Valley - AowVN (cho bản " + GameVersion + ") ===\n");
        try
        {
            var found = FindGames();
            string dir = null;
            if (args.Length > 0 && IsGameDir(args[0])) dir = args[0];
            else if (found.Count == 1) { dir = found[0].path; Console.WriteLine($"Tìm thấy game ({found[0].src}): {dir}"); }
            else if (found.Count > 1)
            {
                Console.WriteLine("Tìm thấy nhiều bản game:");
                for (int i = 0; i < found.Count; i++) Console.WriteLine($"  {i + 1}. [{found[i].src}] {found[i].path}");
                Console.Write("Chọn số: "); if (int.TryParse(Console.ReadLine(), out var k) && k >= 1 && k <= found.Count) dir = found[k - 1].path;
            }
            while (dir == null)
            {
                Console.WriteLine("Không tự tìm thấy game. Dán đường dẫn thư mục game (thư mục có 'Stardew Valley.exe'):");
                var s = (Console.ReadLine() ?? "").Trim().Trim('"');
                if (IsGameDir(s)) dir = s; else Console.WriteLine("  -> Không phải thư mục game, thử lại.");
            }
            var ver = GameVer(dir);
            Console.WriteLine("Phiên bản game: " + (ver ?? "không rõ"));
            bool installed = File.Exists(Path.Combine(dir, Marker));
            Console.WriteLine(installed ? "\nĐã cài việt hóa. 1 = cài lại/cập nhật, 2 = gỡ (trả về tiếng Anh), khác = thoát" : "\n1 = cài việt hóa, khác = thoát");
            Console.Write("> "); var c = (Console.ReadLine() ?? "").Trim();
            if (c == "1")
            {
                if (ver != null && !ver.StartsWith(GameVersion))
                {
                    Console.Write($"CẢNH BÁO: gói này làm cho bản {GameVersion}, game của bạn là {ver}. Cài lệch bản có thể lỗi game. Vẫn cài? (y/N) ");
                    if (!(Console.ReadLine() ?? "").Trim().Equals("y", StringComparison.OrdinalIgnoreCase)) return 1;
                }
                Install(dir);
            }
            else if (c == "2" && installed) Uninstall(dir);
        }
        catch (Exception e) { Console.WriteLine("\nLỖI: " + e.Message); Pause(); return 2; }
        Pause(); return 0;
    }

    static void Pause() { Console.WriteLine("\nNhấn Enter để đóng."); Console.ReadLine(); }

    static bool IsGameDir(string d) => !string.IsNullOrWhiteSpace(d) && Directory.Exists(d) && File.Exists(Path.Combine(d, "Stardew Valley.dll")) && Directory.Exists(Path.Combine(d, "Content"));

    static string GameVer(string d)
    {
        try { return FileVersionInfo.GetVersionInfo(Path.Combine(d, "Stardew Valley.dll")).FileVersion; } catch { return null; }
    }

    static List<(string src, string path)> FindGames()
    {
        var r = new List<(string, string)>();
        void Add(string src, string p) { if (IsGameDir(p) && !r.Any(x => string.Equals(Path.GetFullPath(x.Item2).TrimEnd('\\'), Path.GetFullPath(p).TrimEnd('\\'), StringComparison.OrdinalIgnoreCase))) r.Add((src, p)); }
        // Steam: SteamPath + libraryfolders.vdf, game appid 413150
        try
        {
            var steam = Registry.GetValue(@"HKEY_CURRENT_USER\Software\Valve\Steam", "SteamPath", null) as string
                     ?? Registry.GetValue(@"HKEY_LOCAL_MACHINE\SOFTWARE\WOW6432Node\Valve\Steam", "InstallPath", null) as string;
            if (steam != null)
            {
                var libs = new List<string> { steam };
                var vdf = Path.Combine(steam, "steamapps", "libraryfolders.vdf");
                if (File.Exists(vdf)) foreach (Match m in Regex.Matches(File.ReadAllText(vdf), "\"path\"\\s+\"([^\"]+)\"")) libs.Add(m.Groups[1].Value.Replace(@"\\", @"\"));
                foreach (var lib in libs)
                {
                    var acf = Path.Combine(lib, "steamapps", "appmanifest_413150.acf");
                    var inst = "Stardew Valley";
                    if (File.Exists(acf)) { var m = Regex.Match(File.ReadAllText(acf), "\"installdir\"\\s+\"([^\"]+)\""); if (m.Success) inst = m.Groups[1].Value; }
                    Add("Steam", Path.Combine(lib, "steamapps", "common", inst));
                }
            }
        }
        catch { }
        // GOG: game id 1453375253
        foreach (var k in new[] { @"HKEY_LOCAL_MACHINE\SOFTWARE\WOW6432Node\GOG.com\Games\1453375253", @"HKEY_LOCAL_MACHINE\SOFTWARE\GOG.com\Games\1453375253" })
            try { if (Registry.GetValue(k, "path", null) is string p) Add("GOG", p); } catch { }
        // Epic: manifest *.item (JSON) co DisplayName chua "Stardew"
        try
        {
            var man = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.CommonApplicationData), "Epic", "EpicGamesLauncher", "Data", "Manifests");
            if (Directory.Exists(man)) foreach (var f in Directory.GetFiles(man, "*.item"))
                try
                {
                    using var doc = JsonDocument.Parse(File.ReadAllText(f)); var root = doc.RootElement;
                    if (root.TryGetProperty("DisplayName", out var dn) && (dn.GetString() ?? "").Contains("Stardew", StringComparison.OrdinalIgnoreCase)
                        && root.TryGetProperty("InstallLocation", out var il)) Add("Epic", il.GetString());
                }
                catch { }
        }
        catch { }
        // Thu muc mac dinh
        foreach (var pf in new[] { Environment.GetFolderPath(Environment.SpecialFolder.ProgramFilesX86), Environment.GetFolderPath(Environment.SpecialFolder.ProgramFiles) })
        {
            Add("Steam", Path.Combine(pf, "Steam", "steamapps", "common", "Stardew Valley"));
            Add("GOG", Path.Combine(pf, "GOG Galaxy", "Games", "Stardew Valley"));
        }
        return r;
    }

    static ZipArchive Payload()
    {
        var s = typeof(P).Assembly.GetManifestResourceStream("payload.zip") ?? throw new Exception("thiếu gói dữ liệu việt hóa trong file .exe");
        return new ZipArchive(s, ZipArchiveMode.Read);
    }

    static void Install(string dir)
    {
        using var zip = Payload();
        var files = zip.Entries.Where(e => e.FullName.StartsWith("Content/") && !e.FullName.EndsWith("/")).ToList();
        var bak = Path.Combine(dir, BackupDir);
        int nb = 0, n = 0;
        var moiF = Path.Combine(bak, "_file_moi.txt");
        var moi = new HashSet<string>(File.Exists(moiF) ? File.ReadAllLines(moiF) : Array.Empty<string>());
        foreach (var e in files)
        {
            var rel = e.FullName.Replace('/', Path.DirectorySeparatorChar);
            var dst = Path.Combine(dir, rel);
            var bk = Path.Combine(bak, rel.Substring("Content".Length + 1));
            if (moi.Contains(rel)) { }                          // file do goi them tu lan truoc: khong sao luu
            else if (!File.Exists(dst)) moi.Add(rel);
            else if (!File.Exists(bk)) { Directory.CreateDirectory(Path.GetDirectoryName(bk)); File.Copy(dst, bk); nb++; }
            Directory.CreateDirectory(Path.GetDirectoryName(dst));
            e.ExtractToFile(dst, true); n++;
        }
        Directory.CreateDirectory(bak);
        File.WriteAllLines(moiF, moi.Where(x => x.Length > 0));  // file goi them vao (khong co ban goc) -> xoa khi go
        File.WriteAllText(Path.Combine(dir, Marker), $"{{\"goi\":\"AowVN viet hoa\",\"game\":\"{GameVersion}\",\"so_file\":{n},\"ngay\":\"{DateTime.Now:s}\"}}");
        Console.WriteLine($"\nXONG: đã chép {n} file việt hóa, sao lưu {nb} file gốc vào '{BackupDir}'.");
        Console.WriteLine("Vào game để ngôn ngữ English (bản việt hóa thay chữ tiếng Anh).");
    }

    static void Uninstall(string dir)
    {
        var bak = Path.Combine(dir, BackupDir); int n = 0;
        if (Directory.Exists(bak))
        {
            var moiF = Path.Combine(bak, "_file_moi.txt");
            if (File.Exists(moiF)) { foreach (var rel in File.ReadAllLines(moiF)) { var p = Path.Combine(dir, rel); if (rel.Length > 0 && File.Exists(p)) File.Delete(p); } File.Delete(moiF); }
            foreach (var f in Directory.GetFiles(bak, "*", SearchOption.AllDirectories))
            {
                var dst = Path.Combine(dir, "Content", Path.GetRelativePath(bak, f));
                Directory.CreateDirectory(Path.GetDirectoryName(dst)); File.Copy(f, dst, true); n++;
            }
            Directory.Delete(bak, true);
        }
        File.Delete(Path.Combine(dir, Marker));
        Console.WriteLine($"\nĐã gỡ việt hóa, khôi phục {n} file gốc. (Steam: có thể bấm 'Verify integrity of game files' để chắc chắn.)");
    }
}
