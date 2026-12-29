using System;
using System.IO;
using System.IO.Compression;
using System.Collections;
using System.Collections.Generic;
using System.Security.Cryptography;
using System.Text;
using System.Web.Script.Serialization;

public static class BetaAssetInstaller {
 sealed class ImageEntry { public uint Sector, Count; }
 static Dictionary<string,ImageEntry> imageIndex;
 static string imageGame;
 static JavaScriptSerializer json = new JavaScriptSerializer { MaxJsonLength = int.MaxValue, RecursionLimit = 1024 };
 static Dictionary<string,object> Obj(object value) { return (Dictionary<string,object>)value; }
 static IEnumerable Items(object value) { return (IEnumerable)value; }
 static string Str(Dictionary<string,object> o, string key) { return (string)o[key]; }
 static string Safe(string root, string relative) {
  string full = Path.GetFullPath(Path.Combine(root, relative.Replace('/', Path.DirectorySeparatorChar)));
  if (!full.StartsWith(Path.GetFullPath(root).TrimEnd('\\') + "\\", StringComparison.OrdinalIgnoreCase)) throw new IOException("Invalid package path: " + relative);
  return full;
 }
 public static string Hash(byte[] bytes) {
  using (SHA256 h = SHA256.Create()) return BitConverter.ToString(h.ComputeHash(bytes)).Replace("-", "").ToLowerInvariant();
 }
 public static bool IsGameData(string path) {
  if(String.IsNullOrWhiteSpace(path) || !Directory.Exists(path))return false;
  foreach(string required in new[]{"models/gta3.img","models/gta3.dir","data/gta3.dat","anim/ped.ifp"})
   if(!File.Exists(Safe(path,required)))return false;
  return true; // GTA3.exe is deliberately not required: unmodified re3 is supported.
 }
 public static string ResolveGameData(string selected) {
  if(String.IsNullOrWhiteSpace(selected))throw new IOException("Select a classic GTA III or unmodified re3 data folder.");
  string path=Path.GetFullPath(Environment.ExpandEnvironmentVariables(selected.Trim().Trim('"')));
  if(File.Exists(path))path=Path.GetDirectoryName(path);
  if(IsGameData(path))return path.TrimEnd('\\');
  string parent=Path.GetDirectoryName(path.TrimEnd('\\'));
  if(parent!=null && IsGameData(parent))return parent.TrimEnd('\\');
  foreach(string name in new[]{"gta3pcdata","gta3pc","gta3","re3","game","gamedata"}) {
   string child=Path.Combine(path,name);if(IsGameData(child))return child.TrimEnd('\\');
  }
  if(Directory.Exists(path)) {
   string match=null;
   foreach(string child in Directory.GetDirectories(path))if(IsGameData(child)) {
    if(match!=null)throw new IOException("More than one game-data folder was found. Select the intended GTA III or re3 folder directly.");
    match=child;
   }
   if(match!=null)return match.TrimEnd('\\');
  }
  throw new IOException("No complete classic GTA III / unmodified re3 data found in: "+path+". Select the folder containing models, data and anim, or one of its subfolders. The original GTA3.exe is not required.");
 }
 static byte[] Original(string game, string reference) {
  if (!reference.StartsWith("img:")) return File.ReadAllBytes(Safe(game, reference));
  if(imageIndex==null || !String.Equals(imageGame,game,StringComparison.OrdinalIgnoreCase)) {
   imageIndex=new Dictionary<string,ImageEntry>(StringComparer.OrdinalIgnoreCase);imageGame=game;
   using (BinaryReader index = new BinaryReader(File.OpenRead(Safe(game,"models/gta3.dir")))) {
    if(index.BaseStream.Length%32!=0)throw new IOException("Invalid gta3.dir length.");
   while (index.BaseStream.Position < index.BaseStream.Length) {
    uint sector=index.ReadUInt32(), count=index.ReadUInt32();
    string name=Encoding.ASCII.GetString(index.ReadBytes(24)).TrimEnd('\0');
    if(count!=0)imageIndex[name]=new ImageEntry { Sector=sector,Count=count };
   }
   }
  }
  ImageEntry entry;
  if(imageIndex.TryGetValue(reference.Substring(4),out entry)) {
   using (BinaryReader image=new BinaryReader(File.OpenRead(Safe(game,"models/gta3.img")))) {
     long start=(long)entry.Sector*2048, size=(long)entry.Count*2048;
     if(start<0 || size<12 || start+size>image.BaseStream.Length)throw new IOException("Truncated original model: "+reference);
     image.BaseStream.Position=start;
     byte[] bytes=image.ReadBytes(checked((int)size));
     int length=checked((int)BitConverter.ToUInt32(bytes,4)+12);
     if (length<12 || length>bytes.Length) throw new IOException("Truncated original model: "+reference);
     Array.Resize(ref bytes,length);return bytes;
    }
  }
  throw new IOException("Missing original model: "+reference);
 }
 static byte[] Restore(byte[] source, byte[] payload) {
  string text;
  using (MemoryStream input=new MemoryStream(payload))
  using (GZipStream gzip=new GZipStream(input,CompressionMode.Decompress))
  using (StreamReader reader=new StreamReader(gzip,Encoding.UTF8)) text=reader.ReadToEnd();
  Dictionary<string,object> patch=Obj(json.DeserializeObject(text));
  using (MemoryStream output=new MemoryStream()) {
   foreach(object op in Items(patch["operations"])) {
    if(op is string) { byte[] literal=Convert.FromBase64String((string)op);output.Write(literal,0,literal.Length); }
    else {
     object[] copy=(object[])op;int start=Convert.ToInt32(copy[0]),length=Convert.ToInt32(copy[1]);
     if(start<0 || length<0 || (long)start+length>source.LongLength)throw new IOException("A required source byte range is missing.");
     output.Write(source,start,length);
    }
   }
   return output.ToArray();
  }
 }
 static void Write(string path,byte[] bytes) { Directory.CreateDirectory(Path.GetDirectoryName(path));File.WriteAllBytes(path,bytes); }
 public static void Install(string root,string game) {
  root=Path.GetFullPath(root).TrimEnd('\\');game=ResolveGameData(game);
  if(root.Equals(game,StringComparison.OrdinalIgnoreCase) || root.StartsWith(game+"\\",StringComparison.OrdinalIgnoreCase) || game.StartsWith(root+"\\",StringComparison.OrdinalIgnoreCase)) throw new IOException("Keep the Beta III package and source game data in separate folders, outside one another.");
  imageIndex=null;imageGame=null;
  foreach(string required in new[]{"models/gta3.img","models/gta3.dir","data/gta3.dat","anim/ped.ifp"})
   if(!File.Exists(Safe(game,required))) throw new IOException("Select the classic GTA III root folder. Missing: "+required);
  string bundle=Safe(root,"beta-assets"), staging=Safe(root,".beta-staging-"+Guid.NewGuid().ToString("N"));
  Dictionary<string,object> manifest=Obj(json.DeserializeObject(File.ReadAllText(Safe(bundle,"manifest.json"))));
  int version=Convert.ToInt32(manifest["version"]);if(version!=1 && version!=2)throw new IOException("Unsupported bundle version");
  Directory.CreateDirectory(staging);
  try {
   int done=0,compatibleDifferences=0;List<string> incompatible=new List<string>();
   foreach(object item in Items(manifest["files"])) {
    Dictionary<string,object> row=Obj(item);byte[] payload;
    using(MemoryStream combined=new MemoryStream()) {
     IEnumerable assets=row.ContainsKey("assets")?Items(row["assets"]):new object[]{row["asset"]};
     foreach(object asset in assets) {byte[] part=File.ReadAllBytes(Safe(bundle,(string)asset));combined.Write(part,0,part.Length);}
     payload=combined.ToArray();
    }
    if(row.ContainsKey("base")) {
     string reference=Str(row,"base");byte[] source;
     try { source=Original(game,reference); }
     catch(IOException) { source=new byte[0]; }
     bool exact=Hash(source)==Str(row,"base_sha256");
     try { payload=Restore(source,payload); }
     catch(Exception error) {
      if(!(error is IOException || error is ArgumentException || error is OverflowException))throw;
      incompatible.Add(reference+" -> "+Str(row,"path")+": required source ranges are unavailable.");continue;
     }
     // Clean re3 distributions can differ in bytes this patch never uses.
     // Accept those only when the complete reconstructed resource is exact.
     if(payload.LongLength!=Convert.ToInt64(row["size"]) || Hash(payload)!=Str(row,"sha256")) {
      incompatible.Add(reference+" -> "+Str(row,"path")+": source differs in required data.");continue;
     }
     if(!exact)compatibleDifferences++;
    }
    if(payload.LongLength!=Convert.ToInt64(row["size"]) || Hash(payload)!=Str(row,"sha256")) throw new IOException("Corrupt package asset: "+Str(row,"path"));
    Write(Safe(staging,Str(row,"path")),payload);
    if(++done%100==0)Console.WriteLine("Verified assets: "+done);
   }
   if(incompatible.Count!=0) {
    string details=String.Join(Environment.NewLine,incompatible.GetRange(0,Math.Min(12,incompatible.Count)).ToArray());
    throw new IOException("Source data is incompatible with "+incompatible.Count+" resource(s). No installed assets were changed."+Environment.NewLine+details+Environment.NewLine+"Use a complete, unmodified classic PC GTA III or re3 data folder. Re3.exe is supported; mods and converted assets may require the original data. Run the launcher with -GameData followed by that folder to change source.");
   }
   foreach(object item in Items(manifest["archives"])) {
    Dictionary<string,object> archive=Obj(item);string path=Safe(staging,Str(archive,"path"));Directory.CreateDirectory(Path.GetDirectoryName(path));
    using(BinaryWriter index=new BinaryWriter(File.Create(Path.ChangeExtension(path,".dir"))))
    using(FileStream image=File.Create(Path.ChangeExtension(path,".img"))) {
     foreach(object member in Items(archive["members"])) {
      Dictionary<string,object> row=Obj(member);byte[] data=File.ReadAllBytes(Safe(staging,Str(row,"path")));
      int padding=(2048-data.Length%2048)%2048;
      index.Write(checked((uint)(image.Position/2048)));index.Write(checked((uint)((data.Length+padding)/2048)));
      byte[] name=new byte[24];byte[] encoded=Encoding.ASCII.GetBytes(Str(row,"name"));if(encoded.Length>24)throw new IOException("Invalid archive name");Array.Copy(encoded,name,encoded.Length);index.Write(name);
      image.Write(data,0,data.Length);image.Write(new byte[padding],0,padding);
     }
    }
   }
   // Every reconstructed output is exact before the first installed file changes.
   // Invalidate the old success marker before promotion so interrupted repairs retry.
   string marker=Safe(root,".beta-assets-ready");if(File.Exists(marker))File.Delete(marker);
   foreach(string path in Directory.GetFiles(staging,"*",SearchOption.AllDirectories)) {
    string relative=path.Substring(staging.Length+1);if(relative.StartsWith("archive-members\\",StringComparison.OrdinalIgnoreCase))continue;
    string target=Safe(root,relative);Directory.CreateDirectory(Path.GetDirectoryName(target));File.Copy(path,target,true);
   }
   File.WriteAllText(Safe(root,".beta-assets-ready"),Hash(File.ReadAllBytes(Safe(bundle,"manifest.json"))),Encoding.ASCII);
   Console.WriteLine("Beta III assets installed and verified. Compatible source variations: "+compatibleDifferences);
  } finally { if(Directory.Exists(staging)) Directory.Delete(staging,true); }
 }
}
