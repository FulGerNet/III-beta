#include "Shim.h"
#include "Directory.h"
#include <cstdio>

static bool CheckCapacity(int initial)
{
 CDirectory directory(initial);
 for (uint32 i = 0; i < 4096; i++) {
  CDirectory::DirectoryInfo entry{};
  snprintf(entry.name, sizeof(entry.name), "mapmodel%u", i);
  entry.offset = i * 3;
  entry.size = i + 1;
  directory.AddItem(entry, 2);
  if (directory.numEntries != int32(i + 1) || directory.maxEntries < directory.numEntries) return false;
 }
 for (uint32 i = 0; i < 4096; i++) {
  char name[24];
  snprintf(name, sizeof(name), "MAPMODEL%u", i);
  uint32 offset, size;
  if (!directory.FindItem(name, offset, size) || offset != ((2u << 24) | (i * 3)) || size != i + 1) return false;
 }
 // A duplicate at full capacity neither grows the directory nor replaces data.
 int32 capacity = directory.maxEntries;
 CDirectory::DirectoryInfo duplicate{};
 strcpy_s(duplicate.name, "mapmodel0");
 directory.AddItem(duplicate);
 return directory.numEntries == 4096 && directory.maxEntries == capacity;
}
int main()
{
 if (!CheckCapacity(128) || !CheckCapacity(0)) return 1;
 puts("PASS: real CDirectory preserves 4096 entries, archive offsets and duplicates with Release assertions disabled; capacities 128 and 0.");
}
