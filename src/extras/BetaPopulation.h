#pragma once
namespace BetaPopulation {
bool Enabled();
void ApplyDensityPreferences(bool persist = true);
int Target(int density, int hour, float roadDensity);
bool ReplaySafe();
}
