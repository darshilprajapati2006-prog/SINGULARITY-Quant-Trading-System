
#ifndef MATCHING_ENGINE_HPP
#define MATCHING_ENGINE_HPP

#include "OrderBook.hpp"

#include <cstdint>
#include <memory>
#include <string>
#include <vector>
#include <unordered_set>

struct Trade {
    std::string buy_order_id;
    std::string sell_order_id;

    // Incoming and resting order IDs.
    std::string incoming_order_id;
    std::string resting_order_id;

    double price;
    int quantity;
};

class MatchingEngine {
private:
    OrderBook order_book;

    std::vector<Trade> trades;

    // Track every submitted ID, including cancelled and executed orders.
    std::unordered_set<std::string> seen_order_ids;

    std::uint64_t next_timestamp = 1;

    void match_order(const std::shared_ptr<Order>& incoming_order);

public:
    void submit_order(
        const std::string& order_id,
        OrderType type,
        Side side,
        double price,
        int quantity
    );

    bool cancel_order(const std::string& order_id);

    const std::vector<Trade>& get_trades() const;

    void display_order_book() const;
};

#endif
