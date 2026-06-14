import { ScrollView, Text, View, TouchableOpacity, ActivityIndicator } from "react-native";
import { useEffect, useState } from "react";
import { ScreenContainer } from "@/components/screen-container";
import { useColors } from "@/hooks/use-colors";
import * as Haptics from "expo-haptics";

interface SystemStatus {
  status: "healthy" | "degraded" | "error";
  integrations: {
    twilio: "connected" | "disconnected";
    openai: "connected" | "disconnected";
  };
  timestamp: string;
}

interface ErrorLog {
  id: number;
  message: string;
  timestamp: string;
}

export default function StatusScreen() {
  const colors = useColors();
  const [systemStatus, setSystemStatus] = useState<SystemStatus | null>(null);
  const [errorLogs, setErrorLogs] = useState<ErrorLog[]>([]);
  const [loading, setLoading] = useState(true);
  const [restarting, setRestarting] = useState(false);

  const fetchStatus = async () => {
    try {
      const response = await fetch("http://127.0.0.1:3000/api/v1/system/status");
      const data = await response.json();
      setSystemStatus(data);

      // Mock error logs for demonstration
      setErrorLogs([
        {
          id: 1,
          message: "Successfully connected to Twilio API",
          timestamp: new Date().toISOString(),
        },
        {
          id: 2,
          message: "OpenAI API connection established",
          timestamp: new Date().toISOString(),
        },
      ]);
    } catch (error) {
      console.error("Error fetching status:", error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchStatus();
    const interval = setInterval(fetchStatus, 10000);
    return () => clearInterval(interval);
  }, []);

  const handleRestart = async () => {
    setRestarting(true);
    Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Medium);

    try {
      // Simulate restart
      await new Promise((resolve) => setTimeout(resolve, 2000));
      await fetchStatus();
      Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success);
    } catch (error) {
      console.error("Error restarting system:", error);
      Haptics.notificationAsync(Haptics.NotificationFeedbackType.Error);
    } finally {
      setRestarting(false);
    }
  };

  const getStatusColor = () => {
    if (!systemStatus) return colors.muted;
    switch (systemStatus.status) {
      case "healthy":
        return colors.success;
      case "degraded":
        return colors.warning;
      case "error":
        return colors.error;
      default:
        return colors.muted;
    }
  };

  const getStatusText = () => {
    if (!systemStatus) return "Loading...";
    return systemStatus.status.charAt(0).toUpperCase() + systemStatus.status.slice(1);
  };

  return (
    <ScreenContainer className="p-0">
      <ScrollView contentContainerStyle={{ flexGrow: 1 }} className="bg-background">
        {/* Header */}
        <View className="bg-primary px-6 py-6 gap-2">
          <Text className="text-white text-2xl font-bold">System Status</Text>
          <Text className="text-white/80 text-sm">Monitor API integrations and health</Text>
        </View>

        {/* Content */}
        <View className="px-6 py-6 gap-4">
          {loading ? (
            <View className="items-center justify-center py-8">
              <ActivityIndicator size="large" color={colors.primary} />
            </View>
          ) : (
            <>
              {/* Overall Status */}
              <View className="bg-surface rounded-2xl p-6 border border-border gap-4">
                <View className="flex-row items-center justify-between">
                  <Text className="text-foreground font-semibold text-lg">Overall Status</Text>
                  <View
                    className="w-5 h-5 rounded-full"
                    style={{ backgroundColor: getStatusColor() }}
                  />
                </View>
                <Text className="text-2xl font-bold" style={{ color: getStatusColor() }}>
                  {getStatusText()}
                </Text>
                <Text className="text-muted text-xs">
                  Last updated: {systemStatus?.timestamp ? new Date(systemStatus.timestamp).toLocaleTimeString() : "N/A"}
                </Text>
              </View>

              {/* Integration Status */}
              <View className="gap-3">
                <Text className="text-foreground font-semibold text-lg px-2">Integrations</Text>

                {/* Twilio */}
                <View className="bg-surface rounded-2xl p-4 border border-border flex-row items-center justify-between">
                  <View>
                    <Text className="text-foreground font-semibold">Twilio API</Text>
                    <Text className="text-muted text-xs mt-1">Voice & SMS</Text>
                  </View>
                  <View
                    className="px-3 py-1 rounded-full"
                    style={{
                      backgroundColor:
                        systemStatus?.integrations.twilio === "connected"
                          ? colors.success
                          : colors.error,
                    }}
                  >
                    <Text className="text-white text-xs font-medium">
                      {systemStatus?.integrations.twilio === "connected" ? "Connected" : "Disconnected"}
                    </Text>
                  </View>
                </View>

                {/* OpenAI */}
                <View className="bg-surface rounded-2xl p-4 border border-border flex-row items-center justify-between">
                  <View>
                    <Text className="text-foreground font-semibold">OpenAI API</Text>
                    <Text className="text-muted text-xs mt-1">AI Processing</Text>
                  </View>
                  <View
                    className="px-3 py-1 rounded-full"
                    style={{
                      backgroundColor:
                        systemStatus?.integrations.openai === "connected"
                          ? colors.success
                          : colors.error,
                    }}
                  >
                    <Text className="text-white text-xs font-medium">
                      {systemStatus?.integrations.openai === "connected" ? "Connected" : "Disconnected"}
                    </Text>
                  </View>
                </View>
              </View>

              {/* Error Logs */}
              <View className="gap-3">
                <Text className="text-foreground font-semibold text-lg px-2">Recent Activity</Text>

                {errorLogs.map((log) => (
                  <View key={log.id} className="bg-surface rounded-xl p-3 border border-border">
                    <Text className="text-foreground text-sm">{log.message}</Text>
                    <Text className="text-muted text-xs mt-1">
                      {new Date(log.timestamp).toLocaleTimeString()}
                    </Text>
                  </View>
                ))}
              </View>

              {/* Actions */}
              <TouchableOpacity
                className="bg-primary rounded-xl py-4 px-4 mt-4 active:opacity-80"
                onPress={handleRestart}
                disabled={restarting}
              >
                {restarting ? (
                  <ActivityIndicator color="white" />
                ) : (
                  <Text className="text-white font-semibold text-center">Restart System</Text>
                )}
              </TouchableOpacity>
            </>
          )}
        </View>
      </ScrollView>
    </ScreenContainer>
  );
}
