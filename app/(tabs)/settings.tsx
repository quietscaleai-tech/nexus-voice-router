import { ScrollView, Text, View, TouchableOpacity, TextInput, Switch, ActivityIndicator } from "react-native";
import { useEffect, useState } from "react";
import { ScreenContainer } from "@/components/screen-container";
import { useColors } from "@/hooks/use-colors";
import * as Haptics from "expo-haptics";

interface Settings {
  aiName: string;
  greeting: string;
  businessHoursStart: string;
  businessHoursEnd: string;
  clinicName: string;
  clinicPhone: string;
  notificationsEnabled: boolean;
}

export default function SettingsScreen() {
  const colors = useColors();
  const [settings, setSettings] = useState<Settings>({
    aiName: "Sarah",
    greeting: "Hello! Thank you for calling. Our AI receptionist is ready to help.",
    businessHoursStart: "09:00",
    businessHoursEnd: "17:00",
    clinicName: "Medical & Dental Clinic",
    clinicPhone: "(555) 123-4567",
    notificationsEnabled: true,
  });

  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);

  const handleSave = async () => {
    setSaving(true);
    Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Medium);

    try {
      // Simulate save
      await new Promise((resolve) => setTimeout(resolve, 1000));
      setSaved(true);
      Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success);

      setTimeout(() => setSaved(false), 2000);
    } catch (error) {
      console.error("Error saving settings:", error);
      Haptics.notificationAsync(Haptics.NotificationFeedbackType.Error);
    } finally {
      setSaving(false);
    }
  };

  const updateSetting = (key: keyof Settings, value: any) => {
    setSettings((prev) => ({
      ...prev,
      [key]: value,
    }));
  };

  return (
    <ScreenContainer className="p-0">
      <ScrollView contentContainerStyle={{ flexGrow: 1 }} className="bg-background">
        {/* Header */}
        <View className="bg-primary px-6 py-6 gap-2">
          <Text className="text-white text-2xl font-bold">Settings</Text>
          <Text className="text-white/80 text-sm">Configure AI receptionist behavior</Text>
        </View>

        {/* Content */}
        <View className="px-6 py-6 gap-6">
          {/* AI Personality Section */}
          <View className="gap-3">
            <Text className="text-foreground font-semibold text-lg">AI Personality</Text>

            <View className="gap-2">
              <Text className="text-muted text-sm">AI Assistant Name</Text>
              <TextInput
                value={settings.aiName}
                onChangeText={(text) => updateSetting("aiName", text)}
                placeholder="Enter AI name"
                placeholderTextColor={colors.muted}
                className="bg-surface border border-border rounded-lg px-4 py-3 text-foreground"
              />
            </View>

            <View className="gap-2">
              <Text className="text-muted text-sm">Greeting Message</Text>
              <TextInput
                value={settings.greeting}
                onChangeText={(text) => updateSetting("greeting", text)}
                placeholder="Enter greeting message"
                placeholderTextColor={colors.muted}
                multiline
                numberOfLines={3}
                className="bg-surface border border-border rounded-lg px-4 py-3 text-foreground"
              />
            </View>
          </View>

          {/* Business Hours Section */}
          <View className="gap-3">
            <Text className="text-foreground font-semibold text-lg">Business Hours</Text>

            <View className="flex-row gap-3">
              <View className="flex-1 gap-2">
                <Text className="text-muted text-sm">Start Time</Text>
                <TextInput
                  value={settings.businessHoursStart}
                  onChangeText={(text) => updateSetting("businessHoursStart", text)}
                  placeholder="09:00"
                  placeholderTextColor={colors.muted}
                  className="bg-surface border border-border rounded-lg px-4 py-3 text-foreground"
                />
              </View>

              <View className="flex-1 gap-2">
                <Text className="text-muted text-sm">End Time</Text>
                <TextInput
                  value={settings.businessHoursEnd}
                  onChangeText={(text) => updateSetting("businessHoursEnd", text)}
                  placeholder="17:00"
                  placeholderTextColor={colors.muted}
                  className="bg-surface border border-border rounded-lg px-4 py-3 text-foreground"
                />
              </View>
            </View>
          </View>

          {/* Clinic Information Section */}
          <View className="gap-3">
            <Text className="text-foreground font-semibold text-lg">Clinic Information</Text>

            <View className="gap-2">
              <Text className="text-muted text-sm">Clinic Name</Text>
              <TextInput
                value={settings.clinicName}
                onChangeText={(text) => updateSetting("clinicName", text)}
                placeholder="Enter clinic name"
                placeholderTextColor={colors.muted}
                className="bg-surface border border-border rounded-lg px-4 py-3 text-foreground"
              />
            </View>

            <View className="gap-2">
              <Text className="text-muted text-sm">Clinic Phone Number</Text>
              <TextInput
                value={settings.clinicPhone}
                onChangeText={(text) => updateSetting("clinicPhone", text)}
                placeholder="Enter phone number"
                placeholderTextColor={colors.muted}
                className="bg-surface border border-border rounded-lg px-4 py-3 text-foreground"
              />
            </View>
          </View>

          {/* Notifications Section */}
          <View className="gap-3">
            <Text className="text-foreground font-semibold text-lg">Notifications</Text>

            <View className="bg-surface border border-border rounded-lg p-4 flex-row items-center justify-between">
              <View>
                <Text className="text-foreground font-medium">Enable Notifications</Text>
                <Text className="text-muted text-xs mt-1">Receive alerts for new calls</Text>
              </View>
              <Switch
                value={settings.notificationsEnabled}
                onValueChange={(value) => updateSetting("notificationsEnabled", value)}
                trackColor={{ false: colors.border, true: colors.primary }}
              />
            </View>
          </View>

          {/* Save Button */}
          <View className="gap-3 mt-4">
            <TouchableOpacity
              className="bg-primary rounded-xl py-4 px-4 active:opacity-80"
              onPress={handleSave}
              disabled={saving}
            >
              {saving ? (
                <ActivityIndicator color="white" />
              ) : (
                <Text className="text-white font-semibold text-center">
                  {saved ? "✓ Saved" : "Save Settings"}
                </Text>
              )}
            </TouchableOpacity>

            <TouchableOpacity
              className="bg-surface border border-border rounded-xl py-4 px-4 active:opacity-80"
              onPress={() => {
                Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Light);
              }}
            >
              <Text className="text-foreground font-semibold text-center">Reset to Defaults</Text>
            </TouchableOpacity>
          </View>
        </View>
      </ScrollView>
    </ScreenContainer>
  );
}
