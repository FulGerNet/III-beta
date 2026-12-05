using System;
using System.IO;
using System.IO.Compression;
using System.Collections;
using System.Collections.Generic;
using System.Security.Cryptography;
using System.Text;
using System.Web.Script.Serialization;

public static class BetaAssetInstaller {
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
 static byte[] Original(string game, string reference) {
  if (!reference.StartsWith("img:")) return File.ReadAllBytes(Safe(game, reference));
  using (BinaryReader index = new BinaryReader(File.OpenRead(Safe(game,"models/gta3.dir")))) {
   while (index.BaseStream.Position < index.BaseStream.Length) {
    uint sector=index.ReadUInt32(), count=index.ReadUInt32();
    string name=Encoding.ASCII.GetString(index.ReadBytes(24)).TrimEnd('\0');
    if (!name.Equals(reference.Substring(4),StringComparison.OrdinalIgnoreCase)) continue;
    using (BinaryReader image=new BinaryReader(File.OpenRead(Safe(game,"models/gta3.img")))) {
     image.BaseStream.Position=(long)sector*2048;
     byte[] bytes=image.ReadBytes(checked((int)count*2048));
     int length=checked((int)BitConverter.ToUInt32(bytes,4)+12);
     if (length>bytes.Length) throw new IOException("Truncated original model: "+name);
     Array.Resize(ref bytes,length);return bytes;
    }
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
    else { object[] copy=(object[])op;output.Write(source,Convert.ToInt32(copy[0]),Convert.ToInt32(copy[1])); }
   }
   return output.ToArray();
  }
 }
 static void Write(string path,byte[] bytes) { Directory.CreateDirectory(Path.GetDirectoryName(path));File.WriteAllBytes(path,bytes); }
 public static void Install(string root,string game) {
  root=Path.GetFullPath(root).TrimEnd('\\');game=Path.GetFullPath(game).TrimEnd('\\');
  if(root.Equals(game,StringComparison.OrdinalIgnoreCase) || root.StartsWith(game+"\\",StringComparison.OrdinalIgnoreCase)) throw new IOException("Extract Beta III outside the original GTA III folder.");
  foreach(string required in new[]{"models/gta3.img","models/gta3.dir","data/gta3.dat","anim/ped.ifp"})
   if(!File.Exists(Safe(game,required))) throw new IOException("Select the classic GTA III root folder. Missing: "+required);
  string bundle=Safe(root,"beta-assets"), staging=Safe(root,".beta-staging-"+Guid.NewGuid().ToString("N"));
  Dictionary<string,object> manifest=Obj(json.DeserializeObject(File.ReadAllText(Safe(bundle,"manifest.json"))));
  int version=Convert.ToInt32(manifest["version"]);if(version!=1 && version!=2)throw new IOException("Unsupported bundle version");
  Directory.CreateDirectory(staging);
  try {
   int done=0;
   foreach(object item in Items(manifest["files"])) {
    Dictionary<string,object> row=Obj(item);byte[] payload;
    using(MemoryStream combined=new MemoryStream()) {
     IEnumerable assets=row.ContainsKey("assets")?Items(row["assets"]):new object[]{row["asset"]};
     foreach(object asset in assets) {byte[] part=File.ReadAllBytes(Safe(bundle,(string)asset));combined.Write(part,0,part.Length);}
     payload=combined.ToArray();
    }
    if(row.ContainsKey("base")) {
     byte[] source=Original(game,Str(row,"base"));
     if(Hash(source)!=Str(row,"base_sha256"))throw new IOException("Original game file differs from supported version: "+Str(row,"base"));
     payload=Restore(source,payload);
    }
    if(payload.LongLength!=Convert.ToInt64(row["size"]) || Hash(payload)!=Str(row,"sha256")) throw new IOException("Corrupt package asset: "+Str(row,"path"));
    Write(Safe(staging,Str(row,"path")),payload);
    if(++done%100==0)Console.WriteLine("Verified assets: "+done);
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
   // All base and output hashes are validated before the first installed file changes.
   foreach(string path in Directory.GetFiles(staging,"*",SearchOption.AllDirectories)) {
    string relative=path.Substring(staging.Length+1);if(relative.StartsWith("archive-members\\",StringComparison.OrdinalIgnoreCase))continue;
    string target=Safe(root,relative);Directory.CreateDirectory(Path.GetDirectoryName(target));File.Copy(path,target,true);
   }
   File.WriteAllText(Safe(root,".beta-assets-ready"),Hash(File.ReadAllBytes(Safe(bundle,"manifest.json"))),Encoding.ASCII);
   Console.WriteLine("Beta III assets installed and verified.");
  } finally { if(Directory.Exists(staging)) Directory.Delete(staging,true); }
 }
}
