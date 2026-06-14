import { ScrollView, Text, View, TouchableOpacity, RefreshControl, ActivityIndicator } from "react-native";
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

interface CallStats {
  total_calls: number;
  successful_bookings: number;
  booking_rate: number;
  calls_today: number;
  bookings_today: number;
}

export default function HomeScreen() {
  const colors = useColors();
  const [systemStatus, setSystemStatus] = useState<SystemStatus | null>(null);
  const [callStats, setCallStats] = useState<CallStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  const fetchData = async () => {
    try {
      // Fetch system status
      const statusResponse = await fetch("http://127.0.0.1:3000/api/v1/system/status");
      const statusData = await statusResponse.json();
      setSystemStatus(statusData);

      // Fetch call statistics
      const statsResponse = await fetch("http://127.0.0.1:3000/api/v1/calls?limit=1");
      const statsData = await statsResponse.json();
      
      // Parse stats from response
      const stats: CallStats = {
        total_calls: statsData.total || 0,
        successful_bookings: 0,
        booking_rate: 0,
        calls_today: 0,
        bookings_today: 0,
      };
      setCallStats(stats);
    } catch (error) {
      console.error("Error fetching data:", error);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useEffect(() => {
    fetchData();
    // Refresh every 30 seconds
    const interval = setInterval(fetchData, 30000);
    return () => clearInterval(interval);
  }, []);

  const onRefresh = () => {
    setRefreshing(true);
    fetchData();
    Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Light);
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
      <ScrollView
        contentContainerStyle={{ flexGrow: 1 }}
        refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} />}
      >
        <View className="flex-1 bg-background">
          {/* Header */}
          <View className="bg-primary px-6 py-8 gap-2">
            <Text className="text-white text-3xl font-bold">Nexus Voice Router</Text>
            <Text className="text-white/80 text-sm">AI Receptionist Dashboard</Text>
          </View>

          {/* Status Section */}
          <View className="px-6 py-6 gap-4">
            {loading ? (
              <View className="items-center justify-center py-8">
                <ActivityIndicator size="large" color={colors.primary} />
              </View>
            ) : (
              <>
                {/* System Status Card */}
                <View className="bg-surface rounded-2xl p-6 border border-border gap-3">
                  <View className="flex-row items-center justify-between">
                    <Text className="text-foreground font-semibold text-lg">System Status</Text>
                    <View
                      className="w-4 h-4 rounded-full"
                      style={{ backgroundColor: getStatusColor() }}
                    />
                  </View>
                  <Text className="text-muted text-sm">{getStatusText()}</Text>

                  {/* Integration Status */}
                  <View className="gap-2 mt-2">
                    <View className="flex-row items-center justify-between">
                      <Text className="text-muted text-xs">Twilio API</Text>
                      <Text
                        className="text-xs font-medium"
                        style={{
                          color:
                            systemStatus?.integrations.twilio === "connected"
                              ? colors.success
                              : colors.error,
                        }}
                      >
                        {systemStatus?.integrations.twilio === "connected" ? "✓ Connected" : "✗ Disconnected"}
                      </Text>
                    </View>
                    <View className="flex-row items-center justify-between">
                      <Text className="text-muted text-xs">OpenAI API</Text>
                      <Text
                        className="text-xs font-medium"
                        style={{
                          color:
                            systemStatus?.integrations.openai === "connected"
                              ? colors.success
                              : colors.error,
                        }}
                      >
                        {systemStatus?.integrations.openai === "connected" ? "✓ Connected" : "✗ Disconnected"}
                      </Text>
                    </View>
                  </View>
                </View>

                {/* Call Statistics */}
                <View className="gap-3">
                  <Text className="text-foreground font-semibold text-lg px-2">Today's Activity</Text>

                  <View className="flex-row gap-3">
                    {/* Calls Today */}
                    <View className="flex-1 bg-surface rounded-2xl p-4 border border-border">
                      <Text className="text-muted text-xs mb-1">Calls Today</Text>
                      <Text className="text-foreground text-2xl font-bold">
                        {callStats?.calls_today || 0}
                      </Text>
                    </View>

                    {/* Bookings Today */}
                    <View className="flex-1 bg-surface rounded-2xl p-4 border border-border">
                      <Text className="text-muted text-xs mb-1">Bookings</Text>
                      <Text className="text-foreground text-2xl font-bold">
                        {callStats?.bookings_today || 0}
                      </Text>
                    </View>
                  </View>

                  {/* Booking Rate */}
                  <View className="bg-surface rounded-2xl p-4 border border-border">
                    <Text className="text-muted text-xs mb-1">Booking Rate</Text>
                    <View className="flex-row items-baseline gap-2">
                      <Text className="text-foreground text-2xl font-bold">
                        {callStats?.booking_rate || 0}%
                      </Text>
                      <Text className="text-muted text-xs">
                        {callStats?.successful_bookings || 0} of {callStats?.total_calls || 0} total
                      </Text>
                    </View>
                  </View>
                </View>

                {/* Quick Actions */}
                <View className="gap-3 mt-4">
                  <TouchableOpacity
                    className="bg-primary rounded-xl py-4 px-4 active:opacity-80"
                    onPress={() => {
                      Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Light);
                    }}
                  >
                    <Text className="text-white font-semibold text-center">View All Calls</Text>
                  </TouchableOpacity>

                  <TouchableOpacity
                    className="bg-surface border border-border rounded-xl py-4 px-4 active:opacity-80"
                    onPress={() => {
                      Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Light);
                    }}
                  >
                    <Text className="text-foreground font-semibold text-center">System Status</Text>
                  </TouchableOpacity>
                </View>
              </>
            )}
          </View>
        </View>
      </ScrollView>
    </ScreenContainer>
  );
}
