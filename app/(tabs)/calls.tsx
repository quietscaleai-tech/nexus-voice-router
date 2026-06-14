import { FlatList, Text, View, TouchableOpacity, TextInput, ActivityIndicator } from "react-native";
import { useEffect, useState } from "react";
import { ScreenContainer } from "@/components/screen-container";
import { useColors } from "@/hooks/use-colors";
import * as Haptics from "expo-haptics";

interface Call {
  call_sid: string;
  caller_phone: string;
  call_status: string;
  duration: number;
  booking_confirmed: boolean;
  created_at: string;
}

export default function CallsScreen() {
  const colors = useColors();
  const [calls, setCalls] = useState<Call[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState("");

  const fetchCalls = async () => {
    try {
      const response = await fetch("http://127.0.0.1:3000/api/v1/calls?limit=100");
      const data = await response.json();
      setCalls(data.calls || []);
    } catch (error) {
      console.error("Error fetching calls:", error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchCalls();
  }, []);

  const filteredCalls = calls.filter((call) =>
    call.caller_phone.includes(searchQuery) || call.call_sid.includes(searchQuery)
  );

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString() + " " + date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  };

  const formatDuration = (seconds: number) => {
    if (seconds < 60) return `${seconds}s`;
    const minutes = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${minutes}m ${secs}s`;
  };

  const renderCallCard = ({ item }: { item: Call }) => (
    <TouchableOpacity
      className="bg-surface rounded-xl p-4 mb-3 border border-border active:opacity-80"
      onPress={() => {
        Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Light);
      }}
    >
      <View className="flex-row items-start justify-between mb-2">
        <View className="flex-1">
          <Text className="text-foreground font-semibold">{item.caller_phone}</Text>
          <Text className="text-muted text-xs mt-1">{formatDate(item.created_at)}</Text>
        </View>
        <View
          className="px-2 py-1 rounded-full"
          style={{
            backgroundColor: item.booking_confirmed ? colors.success : colors.warning,
          }}
        >
          <Text className="text-white text-xs font-medium">
            {item.booking_confirmed ? "Booked" : "Pending"}
          </Text>
        </View>
      </View>

      <View className="flex-row items-center justify-between">
        <Text className="text-muted text-sm">Duration: {formatDuration(item.duration)}</Text>
        <Text className="text-muted text-xs">{item.call_status}</Text>
      </View>
    </TouchableOpacity>
  );

  return (
    <ScreenContainer className="p-0">
      <View className="flex-1 bg-background">
        {/* Header */}
        <View className="bg-primary px-6 py-6 gap-4">
          <Text className="text-white text-2xl font-bold">Call Logs</Text>

          {/* Search Bar */}
          <View className="bg-white/20 rounded-lg px-4 py-3 flex-row items-center">
            <TextInput
              placeholder="Search by phone or call ID..."
              placeholderTextColor="rgba(255,255,255,0.5)"
              value={searchQuery}
              onChangeText={setSearchQuery}
              className="flex-1 text-white text-sm"
            />
          </View>
        </View>

        {/* Call List */}
        {loading ? (
          <View className="flex-1 items-center justify-center">
            <ActivityIndicator size="large" color={colors.primary} />
          </View>
        ) : filteredCalls.length === 0 ? (
          <View className="flex-1 items-center justify-center px-6">
            <Text className="text-muted text-center">
              {searchQuery ? "No calls found matching your search." : "No calls yet."}
            </Text>
          </View>
        ) : (
          <FlatList
            data={filteredCalls}
            renderItem={renderCallCard}
            keyExtractor={(item) => item.call_sid}
            contentContainerStyle={{ padding: 16 }}
            scrollEnabled={true}
          />
        )}
      </View>
    </ScreenContainer>
  );
}
