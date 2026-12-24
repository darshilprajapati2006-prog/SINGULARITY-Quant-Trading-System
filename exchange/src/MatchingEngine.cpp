
#include "MatchingEngine.hpp"

#include <algorithm>
#include <iostream>

// Process matching for an incoming order.
void MatchingEngine::match_order(
    const std::shared_ptr<Order>& incoming_order
) {

    while (incoming_order->remaining_quantity > 0) {

        std::shared_ptr<Order> resting_order;

        // Find the best opposite-side order.
        if (incoming_order->side == Side::BUY) {
            resting_order = order_book.best_ask();
        } else {
            resting_order = order_book.best_bid();
        }

        // No opposite-side liquidity available.
        if (!resting_order) {
            break;
        }

        // Check whether the prices cross.
        if (incoming_order->order_type == OrderType::LIMIT) {

            if (incoming_order->side == Side::BUY &&
                resting_order->price > incoming_order->price) {
                break;
            }

            if (incoming_order->side == Side::SELL &&
                resting_order->price < incoming_order->price) {
                break;
            }
        }

        // Calculate traded quantity.
        int traded_quantity = std::min(
            incoming_order->remaining_quantity,
            resting_order->remaining_quantity
        );

        // Execute at the resting order's price.
        double execution_price = resting_order->price;

        incoming_order->remaining_quantity -= traded_quantity;
        resting_order->remaining_quantity -= traded_quantity;

        // Create trade record.
        Trade trade;

        trade.incoming_order_id = incoming_order->order_id;
        trade.resting_order_id = resting_order->order_id;

        if (incoming_order->side == Side::BUY) {
            trade.buy_order_id = incoming_order->order_id;
            trade.sell_order_id = resting_order->order_id;
        } else {
            trade.buy_order_id = resting_order->order_id;
            trade.sell_order_id = incoming_order->order_id;
        }

        trade.price = execution_price;
        trade.quantity = traded_quantity;

        trades.push_back(trade);

        // Print trade execution.
        std::cout << "FILL "
                  << trade.incoming_order_id << " "
                  << trade.resting_order_id << " "
                  << trade.price << " "
                  << trade.quantity << "\n";

        // Remove fully executed resting orders.
        if (resting_order->remaining_quantity == 0) {
            order_book.cancel_order(resting_order->order_id);
        }
    }

    // Handle remaining quantity.
    if (incoming_order->remaining_quantity > 0) {

        // Unfilled limit orders rest in the book.
        if (incoming_order->order_type == OrderType::LIMIT) {

            order_book.add_order(incoming_order);

            std::cout << "REST "
                      << incoming_order->order_id << " "
                      << incoming_order->price << " "
                      << incoming_order->remaining_quantity << "\n";
        }

        // Unfilled market orders expire.
        else {

            std::cout << "EXPIRE "
                      << incoming_order->order_id << " "
                      << incoming_order->remaining_quantity << "\n";
        }
    }
}


// Submit a new order to the matching engine.
void MatchingEngine::submit_order(
    const std::string& order_id,
    OrderType type,
    Side side,
    double price,
    int quantity
) {

    // Validate order details.
    if (order_id.empty() ||
        quantity <= 0 ||
        (type == OrderType::LIMIT && price <= 0) ||
        (type == OrderType::MARKET && price != 0)) {

        std::cout << "REJECT " << order_id << "\n";
        return;
    }

    // Reject previously used order IDs.
    if (seen_order_ids.find(order_id) != seen_order_ids.end()) {

        std::cout << "REJECT " << order_id << "\n";
        return;
    }

    // Permanently register this order ID.
    seen_order_ids.insert(order_id);

    // Create the order.
    auto order = std::make_shared<Order>(
        order_id,
        type,
        side,
        price,
        quantity,
        next_timestamp++
    );

    // Process matching.
    match_order(order);
}


// Cancel an active order.
bool MatchingEngine::cancel_order(const std::string& order_id) {

    auto order = order_book.find_order(order_id);

    if (!order) {
        std::cout << "REJECT " << order_id << "\n";
        return false;
    }

    int cancelled_quantity = order->remaining_quantity;

    order_book.cancel_order(order_id);

    std::cout << "CANCEL "
              << order_id << " "
              << cancelled_quantity << "\n";

    return true;
}


// Return the executed trade history.
const std::vector<Trade>& MatchingEngine::get_trades() const {

    return trades;
}


// Display all remaining orders in the order book.
void MatchingEngine::display_order_book() const {

    std::vector<std::shared_ptr<Order>> open_orders =
        order_book.get_open_orders();

    for (const auto& order : open_orders) {

        std::cout << "OPEN "
                  << order->order_id << " ";

        if (order->side == Side::BUY) {
            std::cout << "B ";
        } else {
            std::cout << "S ";
        }

        std::cout << order->price << " "
                  << order->remaining_quantity << "\n";
    }
}
